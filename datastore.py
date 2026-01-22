"""
Datastore API Client - Optimized for large scale (1M+ domains)
Uses pagination, cursor-based fetching, and batch operations
"""

import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

import requests
from dotenv import load_dotenv

# Load .env before reading env vars
load_dotenv()

DATASTORE_URL = os.getenv("DATASTORE_URL", "http://192.168.3.116/api/v1")
DATASTORE_API_KEY = os.getenv("DATASTORE_API_KEY", "")

# Batch size for parallel fetching
BATCH_SIZE = 50


def _headers():
    return {
        "Content-Type": "application/json",
        "X-API-Key": DATASTORE_API_KEY,
    }


def _fetch_single_domain(item_name: str) -> Optional[Dict[str, Any]]:
    """Fetch a single domain's content"""
    url = f"{DATASTORE_URL}/content/system-registry/domains/{item_name}"
    try:
        resp = requests.get(url, headers=_headers(), timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            content = data.get("data", {}).get("items", [{}])[0].get("content", "{}")
            domain_data = json.loads(content) if isinstance(content, str) else content
            domain_data["_file"] = item_name
            return domain_data
    except Exception:
        pass
    return None


def get_domain_list(
    limit: int = 50, cursor: Optional[int] = None, prefix: Optional[str] = None
) -> Tuple[List[str], Optional[int], int]:
    """
    Get paginated list of domain file names (not content)
    Returns: (items, next_cursor, total_estimate)
    """
    url = f"{DATASTORE_URL}/content/system-registry/domains"
    params = {"limit": limit}

    if cursor:
        params["cursor"] = cursor
    if prefix:
        params["prefix"] = prefix

    resp = requests.get(url, headers=_headers(), params=params, timeout=30)

    if resp.status_code != 200:
        return [], None, 0

    data = resp.json().get("data", {})
    items = data.get("items", [])
    next_cursor = data.get("next_cursor")
    count = data.get("count", len(items))

    return items, next_cursor, count


def get_total_count(prefix: Optional[str] = None) -> int:
    """
    Get total count of domains by iterating through all pages
    Caches result for efficiency
    """
    total = 0
    cursor = None

    while True:
        items, next_cursor, count = get_domain_list(
            limit=1000, cursor=cursor, prefix=prefix
        )
        total += len(items)

        if not next_cursor:
            break
        cursor = next_cursor

    return total


def get_all_domain_names(prefix: Optional[str] = None) -> List[str]:
    """
    Get ALL domain file names (not content) for full listing
    Returns list of all domain filenames
    """
    all_items = []
    cursor = None

    while True:
        items, next_cursor, _ = get_domain_list(
            limit=1000, cursor=cursor, prefix=prefix
        )
        all_items.extend(items)

        if not next_cursor:
            break
        cursor = next_cursor

    return all_items


def get_domains_by_offset(
    offset: int = 0, limit: int = 50, prefix: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get domains using offset-based pagination (for page jumping)
    This fetches the domain list first, then slices by offset
    Returns: {domains: [...], total: int, offset: int, limit: int}
    """
    # Get all domain names first (cached ideally)
    all_names = get_all_domain_names(prefix=prefix)
    total = len(all_names)

    # Slice to get current page
    page_names = all_names[offset : offset + limit]

    if not page_names:
        return {"domains": [], "total": total, "offset": offset, "limit": limit}

    # Fetch content in parallel
    domains = []
    with ThreadPoolExecutor(max_workers=min(BATCH_SIZE, len(page_names))) as executor:
        future_to_item = {
            executor.submit(_fetch_single_domain, item): item for item in page_names
        }
        for future in as_completed(future_to_item):
            result = future.result()
            if result:
                domains.append(result)

    # Sort by domain name for consistency
    domains.sort(key=lambda x: x.get("domain", ""))

    return {"domains": domains, "total": total, "offset": offset, "limit": limit}


def get_domains_paginated(
    limit: int = 50, cursor: Optional[int] = None, search: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get paginated domains with content
    Returns: {domains: [...], next_cursor: int|None, count: int}
    """
    # Get list of domain files
    items, next_cursor, count = get_domain_list(
        limit=limit, cursor=cursor, prefix=search if search else None
    )

    if not items:
        return {"domains": [], "next_cursor": None, "count": 0}

    # Fetch content in parallel
    domains = []
    with ThreadPoolExecutor(max_workers=min(BATCH_SIZE, len(items))) as executor:
        future_to_item = {
            executor.submit(_fetch_single_domain, item): item for item in items
        }
        for future in as_completed(future_to_item):
            result = future.result()
            if result:
                domains.append(result)

    # Sort by domain name for consistency
    domains.sort(key=lambda x: x.get("domain", ""))

    return {"domains": domains, "next_cursor": next_cursor, "count": count}


def search_domains(
    query: str, limit: int = 50, search_field: str = "domain"
) -> List[Dict[str, Any]]:
    """
    Search domains by field value
    For now, uses prefix matching on filename (domain.json)
    For more advanced search, would need datastore support or local index
    """
    # Use prefix search on file names
    items, _, _ = get_domain_list(limit=limit, prefix=query)

    if not items:
        return []

    # Fetch content in parallel
    domains = []
    with ThreadPoolExecutor(max_workers=min(BATCH_SIZE, len(items))) as executor:
        future_to_item = {
            executor.submit(_fetch_single_domain, item): item for item in items
        }
        for future in as_completed(future_to_item):
            result = future.result()
            if result:
                domains.append(result)

    # Sort results: exact match first, then by how close to query
    query_lower = query.lower()

    def sort_key(d):
        domain = d.get("domain", "").lower()
        # Exact match (without .com etc) gets priority 0
        if domain.startswith(query_lower + ".") or domain == query_lower:
            return (0, domain)
        # Starts with query gets priority 1
        if domain.startswith(query_lower):
            return (1, domain)
        # Contains query gets priority 2
        if query_lower in domain:
            return (2, domain)
        # Otherwise alphabetical
        return (3, domain)

    domains.sort(key=sort_key)
    return domains


def get_domain(domain_file: str) -> Optional[Dict[str, Any]]:
    """Get a single domain by filename"""
    return _fetch_single_domain(domain_file)


def update_domain(domain_file: str, data: Dict[str, Any]) -> bool:
    """Update a single domain registration"""
    # Remove internal fields before saving
    save_data = {k: v for k, v in data.items() if not k.startswith("_")}

    url = f"{DATASTORE_URL}/content"
    payload = {
        "namespace": "system-registry",
        "scope": "domains",
        "items": [{"name": domain_file, "content": json.dumps(save_data)}],
    }
    resp = requests.post(url, headers=_headers(), json=payload, timeout=30)
    return resp.status_code == 200


def bulk_update_domains(domains: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Bulk update multiple domain registrations
    Handles large batches by splitting into chunks
    """
    if not domains:
        return {"success": True, "updated": 0}

    url = f"{DATASTORE_URL}/content"
    total_updated = 0
    errors = []

    # Process in chunks of 100 to avoid timeout
    chunk_size = 100
    for i in range(0, len(domains), chunk_size):
        chunk = domains[i : i + chunk_size]

        items = []
        for domain in chunk:
            domain_copy = domain.copy()
            file_name = domain_copy.pop(
                "_file", f"{domain_copy.get('domain', 'unknown')}.json"
            )
            # Remove other internal fields
            save_data = {k: v for k, v in domain_copy.items() if not k.startswith("_")}
            items.append({"name": file_name, "content": json.dumps(save_data)})

        payload = {"namespace": "system-registry", "scope": "domains", "items": items}

        try:
            resp = requests.post(url, headers=_headers(), json=payload, timeout=60)
            if resp.status_code in [200, 201]:
                # Check response body for success status
                resp_data = resp.json()
                if resp_data.get("status") == "success":
                    total_updated += len(items)
                else:
                    errors.append(
                        f"Chunk {i // chunk_size + 1}: {resp_data.get('message', 'Unknown error')}"
                    )
            else:
                errors.append(f"Chunk {i // chunk_size + 1}: HTTP {resp.status_code}")
        except Exception as e:
            errors.append(f"Chunk {i // chunk_size + 1}: {str(e)}")

    if errors:
        return {"success": False, "updated": total_updated, "error": "; ".join(errors)}

    return {"success": True, "updated": total_updated}


def delete_domain(domain_file: str) -> bool:
    """Delete a domain registration"""
    url = f"{DATASTORE_URL}/content/system-registry/domains/{domain_file}"
    resp = requests.delete(url, headers=_headers(), timeout=30)
    return resp.status_code == 200


def get_industries() -> List[str]:
    """Get list of all industries (uses same endpoint as get_industry_list)"""
    url = f"{DATASTORE_URL}/namespaces"
    try:
        resp = requests.get(url, headers=_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            namespaces = data.get("namespaces", [])
            # Filter out system-registry (it's for domain registrations)
            industries = [n for n in namespaces if n != "system-registry"]
            return sorted(industries)
    except Exception:
        pass
    return []


def get_domains_by_industry(industry: str, limit: int = 50) -> List[Dict[str, Any]]:
    """
    Get domains filtered by industry
    Note: This requires fetching and filtering since datastore doesn't support field filtering
    For production, consider adding an industry index in datastore
    """
    # For now, fetch a batch and filter client-side
    # In production, you'd want an index: system-registry/domains-by-industry/{industry}
    result = get_domains_paginated(limit=limit * 3)  # Fetch more to filter

    filtered = [d for d in result["domains"] if d.get("industry") == industry]
    return filtered[:limit]


# ============================================================================
# Industry Default Data Functions
# ============================================================================
# Structure: Industries are namespaces, files are in _default scope
# API: GET /api/v1/namespaces → list industries
# API: GET /api/v1/content/{industry}/_default → list files
# API: GET /api/v1/content/{industry}/_default/{filename} → get file content


def get_industry_list() -> List[str]:
    """Get list of all industries (namespaces) from datastore"""
    url = f"{DATASTORE_URL}/namespaces"
    try:
        resp = requests.get(url, headers=_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            namespaces = data.get("namespaces", [])
            # Filter out system-registry (it's for domain registrations)
            industries = [n for n in namespaces if n != "system-registry"]
            return sorted(industries)
    except Exception:
        pass
    return []


def get_industry_files(industry: str) -> List[Dict[str, str]]:
    """
    Get all files for an industry from _default scope
    Returns list of {path, type} where type is 'json', 'text', etc.
    """
    files = []

    # Get all items in the _default scope
    url = f"{DATASTORE_URL}/content/{industry}/_default"
    try:
        resp = requests.get(url, headers=_headers(), params={"limit": 1000}, timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            items = data.get("items", [])

            for item in items:
                path = item if isinstance(item, str) else item.get("name", "")
                if path:
                    # Determine file type
                    if path.endswith(".json"):
                        file_type = "json"
                    elif path.endswith(
                        (".txt", ".md", ".html", ".css", ".js", ".xml", ".yml", ".yaml")
                    ):
                        file_type = "text"
                    elif path.endswith(
                        (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico")
                    ):
                        file_type = "image"
                    else:
                        file_type = "binary"

                    files.append({"path": path, "type": file_type})
    except Exception:
        pass

    return files


def get_industry_file_content(industry: str, file_path: str) -> Optional[str]:
    """Get content of a specific file in an industry's _default scope"""
    url = f"{DATASTORE_URL}/content/{industry}/_default/{file_path}"
    try:
        resp = requests.get(url, headers=_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get("data", {}).get("items", [])
            if items:
                content = items[0].get("content", "")
                return content
    except Exception:
        pass
    return None


def save_industry_file(industry: str, file_path: str, content: str) -> bool:
    """Save content to a specific file in an industry's _default scope"""
    url = f"{DATASTORE_URL}/content"
    payload = {
        "namespace": industry,
        "scope": "_default",
        "items": [{"name": file_path, "content": content}],
    }
    try:
        resp = requests.post(url, headers=_headers(), json=payload, timeout=30)
        if resp.status_code in [200, 201]:
            resp_data = resp.json()
            return resp_data.get("status") == "success"
    except Exception:
        pass
    return False


# ============================================================================
# Industry Image Functions (S3-compatible objects)
# ============================================================================
# Images are stored in S3-compatible storage accessed via /objects API
# images.json contains the mapping of logical paths to actual image keys


def get_industry_images(industry: str) -> List[str]:
    """Get list of all image keys for an industry from _default scope"""
    url = f"{DATASTORE_URL}/objects/{industry}/_default"
    try:
        resp = requests.get(url, headers=_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            keys = data.get("keys", [])
            return keys
    except Exception:
        pass
    return []


def get_image_base64(industry: str, image_key: str) -> Optional[Dict[str, str]]:
    """Get image as base64 with content type for display in UI"""
    url = f"{DATASTORE_URL}/objects/{industry}/_default/{image_key}"
    try:
        resp = requests.get(url, headers=_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {}).get("object", {})
            if data.get("found"):
                return {
                    "content": data.get("content", ""),
                    "content_type": data.get("content_type", "image/webp"),
                }
    except Exception:
        pass
    return None


def search_industry_files(industry: str, query: str) -> List[Dict[str, str]]:
    """Search files within an industry by filename"""
    all_files = get_industry_files(industry)
    query_lower = query.lower()

    # Filter and sort by relevance
    matching = [f for f in all_files if query_lower in f["path"].lower()]

    def sort_key(f):
        path = f["path"].lower()
        # Exact filename match
        if path.split("/")[-1] == query_lower:
            return (0, path)
        # Starts with
        if path.split("/")[-1].startswith(query_lower):
            return (1, path)
        # Contains
        return (2, path)

    matching.sort(key=sort_key)
    return matching


# ============================================================================
# Domain-Specific Data Functions (with fallback to _default)
# ============================================================================
# Domain data is stored in: {industry}/{domain}/ scope
# Falls back to: {industry}/_default/ scope


def _fetch_domain_scope_files(industry: str, domain: str) -> List[str]:
    """Get list of files that exist in domain-specific scope"""
    url = f"{DATASTORE_URL}/content/{industry}/{domain}"
    try:
        resp = requests.get(url, headers=_headers(), params={"limit": 1000}, timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            items = data.get("items", [])
            return [
                item if isinstance(item, str) else item.get("name", "")
                for item in items
            ]
    except Exception:
        pass
    return []


def _fetch_domain_scope_images(industry: str, domain: str) -> List[str]:
    """Get list of images that exist in domain-specific scope"""
    url = f"{DATASTORE_URL}/objects/{industry}/{domain}"
    try:
        resp = requests.get(url, headers=_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            return data.get("keys", [])
    except Exception:
        pass
    return []


def get_domain_data_parallel(industry: str, domain: str) -> Dict[str, Any]:
    """
    Fetch all domain data in parallel for better performance.
    Returns {files: [...], images: [...]}
    """
    results = {
        "domain_files": [],
        "default_files": [],
        "domain_images": [],
        "default_images": [],
    }

    def fetch_domain_files():
        results["domain_files"] = _fetch_domain_scope_files(industry, domain)

    def fetch_default_files():
        results["default_files"] = get_industry_files(industry)

    def fetch_domain_images():
        results["domain_images"] = _fetch_domain_scope_images(industry, domain)

    def fetch_default_images():
        results["default_images"] = get_industry_images(industry)

    # Run all fetches in parallel
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [
            executor.submit(fetch_domain_files),
            executor.submit(fetch_default_files),
            executor.submit(fetch_domain_images),
            executor.submit(fetch_default_images),
        ]
        for f in as_completed(futures):
            pass  # Just wait for completion

    # Process files
    domain_file_set = set(results["domain_files"])
    files = []
    for f in results["default_files"]:
        path = f["path"]
        source = "domain" if path in domain_file_set else "default"
        files.append({"path": path, "type": f["type"], "source": source})

    # Add domain-only files
    default_paths = {f["path"] for f in results["default_files"]}
    for path in results["domain_files"]:
        if path not in default_paths:
            if path.endswith(".json"):
                file_type = "json"
            elif path.endswith(
                (".txt", ".md", ".html", ".css", ".js", ".xml", ".yml", ".yaml")
            ):
                file_type = "text"
            else:
                file_type = "binary"
            files.append({"path": path, "type": file_type, "source": "domain"})

    # Process images
    domain_img_set = set(results["domain_images"])
    images = []
    for path in results["default_images"]:
        source = "domain" if path in domain_img_set else "default"
        images.append({"path": path, "source": source})

    # Add domain-only images
    default_img_set = set(results["default_images"])
    for path in results["domain_images"]:
        if path not in default_img_set:
            images.append({"path": path, "source": "domain"})

    return {"files": files, "images": images}


def get_domain_files_with_fallback(industry: str, domain: str) -> List[Dict[str, Any]]:
    """
    Get all files for a domain, showing which are domain-specific vs inherited.
    Returns list of {path, type, source} where source is 'domain' or 'default'
    """
    # Get domain-specific files
    domain_files = set(_fetch_domain_scope_files(industry, domain))

    # Get all default files
    default_files = get_industry_files(industry)

    result = []
    for f in default_files:
        path = f["path"]
        source = "domain" if path in domain_files else "default"
        result.append({"path": path, "type": f["type"], "source": source})

    # Add any domain-specific files not in default
    default_paths = {f["path"] for f in default_files}
    for path in domain_files:
        if path not in default_paths:
            # Determine file type
            if path.endswith(".json"):
                file_type = "json"
            elif path.endswith(
                (".txt", ".md", ".html", ".css", ".js", ".xml", ".yml", ".yaml")
            ):
                file_type = "text"
            elif path.endswith(
                (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico")
            ):
                file_type = "image"
            else:
                file_type = "binary"
            result.append({"path": path, "type": file_type, "source": "domain"})

    return result


def get_domain_images_with_fallback(industry: str, domain: str) -> List[Dict[str, Any]]:
    """
    Get all images for a domain, showing which are domain-specific vs inherited.
    Returns list of {path, source} where source is 'domain' or 'default'
    """
    # Get domain-specific images
    domain_images = set(_fetch_domain_scope_images(industry, domain))

    # Get all default images
    default_images = get_industry_images(industry)

    result = []
    for path in default_images:
        source = "domain" if path in domain_images else "default"
        result.append({"path": path, "source": source})

    # Add any domain-specific images not in default
    default_set = set(default_images)
    for path in domain_images:
        if path not in default_set:
            result.append({"path": path, "source": "domain"})

    return result


def get_domain_file_content(
    industry: str, domain: str, file_path: str
) -> Tuple[Optional[str], str]:
    """
    Get content of a file for a domain with fallback.
    Returns (content, source) where source is 'domain' or 'default'
    """
    # Try domain scope first
    url = f"{DATASTORE_URL}/content/{industry}/{domain}/{file_path}"
    try:
        resp = requests.get(url, headers=_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get("data", {}).get("items", [])
            if items and items[0].get("content"):
                return items[0].get("content", ""), "domain"
    except Exception:
        pass

    # Fallback to default scope
    content = get_industry_file_content(industry, file_path)
    if content is not None:
        return content, "default"

    return None, "none"


def save_domain_file(industry: str, domain: str, file_path: str, content: str) -> bool:
    """Save content to domain-specific scope (creates override) and set has_custom_data flag"""
    url = f"{DATASTORE_URL}/content"
    payload = {
        "namespace": industry,
        "scope": domain,
        "items": [{"name": file_path, "content": content}],
    }
    try:
        resp = requests.post(url, headers=_headers(), json=payload, timeout=30)
        if resp.status_code in [200, 201]:
            resp_data = resp.json()
            if resp_data.get("status") == "success":
                # Also update domain registration to set has_custom_data=true
                _set_domain_has_custom_data(domain, True)
                return True
    except Exception:
        pass
    return False


def _set_domain_has_custom_data(domain: str, has_custom: bool) -> bool:
    """Update domain registration to set has_custom_data flag"""
    try:
        # Get current domain data
        domain_data = get_domain(f"{domain}.json")
        if domain_data:
            domain_data["has_custom_data"] = has_custom
            # Save back
            result = bulk_update_domains([domain_data])
            return result.get("success", False)
    except Exception:
        pass
    return False


def delete_domain_file(industry: str, domain: str, file_path: str) -> bool:
    """Delete a domain-specific file (reverts to default)"""
    url = f"{DATASTORE_URL}/content/{industry}/{domain}/{file_path}"
    try:
        resp = requests.delete(url, headers=_headers(), timeout=30)
        if resp.status_code in [200, 204]:
            # Check if any overrides remain, if not set has_custom_data=false
            remaining = _fetch_domain_scope_files(industry, domain)
            remaining_images = _fetch_domain_scope_images(industry, domain)
            if not remaining and not remaining_images:
                _set_domain_has_custom_data(domain, False)
            return True
    except Exception:
        pass
    return False


def get_domain_image_base64(
    industry: str, domain: str, image_key: str
) -> Tuple[Optional[Dict[str, str]], str]:
    """
    Get image as base64 with fallback to default.
    Returns (image_data, source) where source is 'domain' or 'default'
    """
    # Try domain scope first
    url = f"{DATASTORE_URL}/objects/{industry}/{domain}/{image_key}"
    try:
        resp = requests.get(url, headers=_headers(), timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {}).get("object", {})
            if data.get("found"):
                return {
                    "content": data.get("content", ""),
                    "content_type": data.get("content_type", "image/webp"),
                }, "domain"
    except Exception:
        pass

    # Fallback to default
    img_data = get_image_base64(industry, image_key)
    if img_data:
        return img_data, "default"

    return None, "none"


def save_domain_image(
    industry: str, domain: str, image_key: str, content_b64: str, content_type: str
) -> bool:
    """Save image to domain-specific scope (creates override) and set has_custom_data flag"""
    url = f"{DATASTORE_URL}/objects"
    payload = {
        "namespace": industry,
        "scope": domain,
        "key": image_key,
        "content": content_b64,
        "content_type": content_type,
    }
    try:
        resp = requests.post(url, headers=_headers(), json=payload, timeout=30)
        if resp.status_code in [200, 201]:
            # Also update domain registration to set has_custom_data=true
            _set_domain_has_custom_data(domain, True)
            return True
    except Exception:
        pass
    return False


def delete_domain_image(industry: str, domain: str, image_key: str) -> bool:
    """Delete a domain-specific image (reverts to default)"""
    url = f"{DATASTORE_URL}/objects/{industry}/{domain}/{image_key}"
    try:
        resp = requests.delete(url, headers=_headers(), timeout=30)
        if resp.status_code in [200, 204]:
            # Check if any overrides remain, if not set has_custom_data=false
            remaining = _fetch_domain_scope_files(industry, domain)
            remaining_images = _fetch_domain_scope_images(industry, domain)
            if not remaining and not remaining_images:
                _set_domain_has_custom_data(domain, False)
            return True
    except Exception:
        pass
    return False


# ============================================================================
# Template Registry Functions
# ============================================================================
# Templates are stored in: system-registry/templates/{template_id}.json
# Each template defines available styles and HAProxy backend info


def get_templates() -> List[Dict[str, Any]]:
    """Get all template definitions from system-registry/templates/"""
    url = f"{DATASTORE_URL}/content/system-registry/templates"
    try:
        resp = requests.get(url, headers=_headers(), params={"limit": 100}, timeout=30)
        if resp.status_code == 200:
            data = resp.json().get("data", {})
            items = data.get("items", [])

            templates = []
            # Fetch each template's content in parallel
            with ThreadPoolExecutor(max_workers=min(10, len(items) or 1)) as executor:
                futures = {}
                for item in items:
                    item_name = item if isinstance(item, str) else item.get("name", "")
                    if item_name:
                        futures[executor.submit(_fetch_template, item_name)] = item_name

                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        templates.append(result)

            return sorted(templates, key=lambda x: x.get("name", ""))
    except Exception:
        pass
    return []


def _fetch_template(template_file: str) -> Optional[Dict[str, Any]]:
    """Fetch a single template's content"""
    url = f"{DATASTORE_URL}/content/system-registry/templates/{template_file}"
    try:
        resp = requests.get(url, headers=_headers(), timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            content = data.get("data", {}).get("items", [{}])[0].get("content", "{}")
            template_data = json.loads(content) if isinstance(content, str) else content
            template_data["_file"] = template_file
            return template_data
    except Exception:
        pass
    return None


def get_template(template_id: str) -> Optional[Dict[str, Any]]:
    """Get a single template by ID"""
    return _fetch_template(f"{template_id}.json")


def save_template(template_data: Dict[str, Any]) -> bool:
    """Save a template definition"""
    template_id = template_data.get("id")
    if not template_id:
        return False

    # Remove internal fields
    save_data = {k: v for k, v in template_data.items() if not k.startswith("_")}

    url = f"{DATASTORE_URL}/content"
    payload = {
        "namespace": "system-registry",
        "scope": "templates",
        "items": [{"name": f"{template_id}.json", "content": json.dumps(save_data)}],
    }
    try:
        resp = requests.post(url, headers=_headers(), json=payload, timeout=30)
        if resp.status_code in [200, 201]:
            return resp.json().get("status") == "success"
    except Exception:
        pass
    return False


def delete_template(template_id: str) -> bool:
    """Delete a template definition"""
    url = f"{DATASTORE_URL}/content/system-registry/templates/{template_id}.json"
    try:
        resp = requests.delete(url, headers=_headers(), timeout=30)
        return resp.status_code in [200, 204]
    except Exception:
        pass
    return False


def get_template_styles(template_id: str) -> List[Dict[str, str]]:
    """Get available styles for a template"""
    template = get_template(template_id)
    if template:
        return template.get("styles", [])
    return []
