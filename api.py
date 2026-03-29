import time
import json
import logging
import requests
from urllib.parse import quote
from typing import Optional

from config import config

logger = logging.getLogger(__name__)

#region Collection
class Collection :
  def __init__(self, id, name):
    self.id = id
    self.name = name

  def __str__(self):
    return f"Collection(id={self.id}, name={self.name})"
#endregion Collection

#region CivitaiAPI
class CivitaiAPI:
    """Client for interacting with CivitAI's TRPC API."""
    
    BASE_URL = "https://civitai.com/api/trpc"
    
    BROWSING_LEVEL_ALL = 31;
    
    
    def __init__(self, api_key=None):
        """Initialize the API client with the provided API key."""
        self.api_key = api_key or config.get('api_key')
        
        # Check if API key is available
        if not self.api_key:
            logger.error("No API key found! Please make sure you have set your API key in the configuration.")
            self.headers = {}  # Empty headers if no API key
        else:
            # Simple authorization header, exactly like the original script
            self.headers = {'Authorization': 'Bearer ' + self.api_key}
            
    def get_me(self) :
        # TODO
        logger.info("Fetching current user's details")
        
    def get_posts_by_user(self, username: str, cursor: Optional[str] = None) :
        # TODO
        logger.info(f"Fetching posts for user: {username} with cursor: {cursor}")
    
    
    def get_my_collections(self) -> Optional[list[Collection]]:
        """Get a list of the current user's collections"""
        logger.info("Fetching user's collections")
        
        # Create request data
        request_data = {
            "json":{
                "permissions":["ADD","ADD_REVIEW","MANAGE"],
                "type":"Image",
                "authed":True
            }
        }
        
        # Encode parameters
        encoded_input = quote(json.dumps(request_data, separators=(',', ':')))
        url = f"{self.BASE_URL}/collection.getAllUser?input={encoded_input}"
        
        try:
            # Make direct request with just the authorization header
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            
            collections = []
            
            for collection in result.get("result", {}).get("data", {}).get("json") :
                if isinstance(collection, dict) and "id" in collection and "name" in collection :
                    logger.debug(f"Found collection: {collection['name']} (ID: {collection['id']})")
                    collections.append(Collection(collection["id"], collection["name"]))
                else :
                    logger.warning(f"Unexpected collection format: {collection}")
        
            return collections
        except Exception as e:
            logger.error(f"Error fetching user's collections: {e}")
            return None
    
    
    def get_collection_by_id(self, collection_id: str) -> Optional[dict]:
        """Get details of a collection by its ID."""
        logger.info(f"Fetching collection with ID: {collection_id}")
        
        # Create request data
        request_data = {
            "json": {
                "id": int(collection_id),
                "authed": True
            }
        }
        
        # Encode parameters
        encoded_input = quote(json.dumps(request_data, separators=(',', ':')))
        url = f"{self.BASE_URL}/collection.getById?input={encoded_input}"
        
        try:
            # Make direct request with just the authorization header
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            
            return result.get("result", {}).get("data", {}).get("json")
        except Exception as e:
            logger.error(f"Error fetching collection {collection_id}: {e}")
            return None
    
    
    def get_images_by_request_data(self, request_data: dict) -> dict:
        """Get images based on custom request data with pagination support."""
        encoded_input = quote(json.dumps(request_data, separators=(',', ':')))
        url = f"{self.BASE_URL}/image.getInfinite?input={encoded_input}"
        logger.debug(f"Request URL: {url}")
        logger.debug(f"Request headers: {self.headers}")
        logger.debug(f"Request data: {request_data}")
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            items = result.get('result', {}).get('data', {}).get('json', {}).get('items', [])
            next_cursor = result.get('result', {}).get('data', {}).get('json', {}).get('nextCursor')
            logger.debug(f"Retrieved {len(items)} items, next cursor: {next_cursor}")
            return {
                "items": items,
                "nextCursor": next_cursor
            }
        except Exception as e:
            logger.error(f"Error fetching image information: {e}")
            if 'response' in locals():
                logger.error(f"Response status: {response.status_code}")
                logger.error(f"Response content: {response.text[:500]}")
            return {"items": [], "nextCursor": None}
    
    
    def get_images_by_user(self, username: str, cursor: Optional[str] = None, filters: Optional[dict] = None) -> dict:
        """Get images uploaded by a specific user with pagination support."""
        request_data = {
            "json": {
                "username": username,
                "period": "AllTime",
                "sort": "Newest",
                "browsingLevel": self.BROWSING_LEVEL_ALL,
                "include": ["cosmetics"],
                "cursor": cursor,
                "authed": True
            }
        }
        # Apply filters if provided
        if filters:
            request_data["json"].update(filters)
        if cursor is None:
            request_data["meta"] = {"values": {"cursor": ["undefined"]}}
        logger.info(f"Fetching images by user {username}{' with cursor' if cursor else ''}")
        
        return self.get_images_by_request_data(request_data)
    
    
    def get_images_in_collection(self, collection_id: str, cursor: Optional[str] = None, filters: Optional[dict] = None) -> dict:
        """Get images in a collection with pagination support and optional filters."""
        request_data = {
            "json": {
                "collectionId": int(collection_id),
                "period": "AllTime",
                "sort": "Newest",
                "browsingLevel": self.BROWSING_LEVEL_ALL,
                "include": ["cosmetics"],
                "cursor": cursor,
                "authed": True
            }
        }
        # Apply filters if provided
        if filters:
            request_data["json"].update(filters)
        if cursor is None:
            request_data["meta"] = {"values": {"cursor": ["undefined"]}}
        logger.info(f"Fetching images in collection {collection_id}{' with cursor' if cursor else ''} (filters: {filters})")
        
        return self.get_images_by_request_data(request_data)
    

    def get_all_images_in_collection(self, collection_id : str, filters: dict = None) -> list[dict]:
        """Get all images in a collection by handling pagination and optional filters."""
        all_images = []
        cursor : Optional[str] = None
        batch_count = 0
        logger.info(f"Starting retrieval of all images from collection {collection_id} (filters: {filters})")
        while True:
            batch_count += 1
            logger.debug(f"Retrieving batch #{batch_count} of images...")
            result = self.get_images_in_collection(collection_id, cursor, filters)
            if not result or not result.get("items"):
                if not all_images:
                    logger.error(f"No images found in collection {collection_id}")
                break
            batch_items = result.get("items", [])
            logger.debug(f"Retrieved batch of {len(batch_items)} images from collection {collection_id}")
            if batch_items and len(batch_items) > 0 and batch_count == 1:
                first_item = batch_items[0]
                logger.debug(f"First item sample - ID: {first_item.get('id')}, Name: {first_item.get('name')}, URL: {first_item.get('url')}")
            all_images.extend(batch_items)
            cursor = result.get("nextCursor")
            logger.debug(f"Next cursor: {cursor}")
            if not cursor:
                logger.debug("No more pages to retrieve")
                break
        logger.info(f"Retrieved a total of {len(all_images)} images from collection {collection_id}")
        return all_images
    
    def get_post_by_id(self, post_id: str) -> Optional[dict]:
        """Get details of a post by its ID."""
        logger.info(f"Fetching post with ID: {post_id}")
        
        # Create request data
        request_data = {
            "json": {
                "id": int(post_id),
                "authed": True
            }
        }
        
        # Encode parameters
        encoded_input = quote(json.dumps(request_data, separators=(',', ':')))
        url = f"{self.BASE_URL}/post.get?input={encoded_input}"
        
        try:
            # Make direct request with just the authorization header
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            
            return result.get("result", {}).get("data", {}).get("json")
        except Exception as e:
            logger.error(f"Error fetching post {post_id}: {e}")
            return None
    
    def get_images_in_post(self, post_id: str, cursor: str = None) -> dict:
        """Get images in a post with pagination support."""
        # Create the request data
        request_data = {
            "json": {
                "postId": int(post_id),
                "browsingLevel": 31,  # 31 = 1(PG) + 2(PG-13) + 4(R) + 8(X) + 16(XXX)
                "cursor": cursor,
                "authed": True
            }
        }
        
        # Add meta field only for the first request (when cursor is None)
        if cursor is None:
            request_data["meta"] = {"values": {"cursor": ["undefined"]}}
        
        # Construct the URL
        encoded_input = quote(json.dumps(request_data, separators=(',', ':')))
        url = f"{self.BASE_URL}/image.getInfinite?input={encoded_input}"
        
        logger.info(f"Fetching images in post {post_id}{' with cursor' if cursor else ''}")
        
        try:
            # Make direct request with just the authorization header
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            
            # Extract the data
            items = result.get('result', {}).get('data', {}).get('json', {}).get('items', [])
            next_cursor = result.get('result', {}).get('data', {}).get('json', {}).get('nextCursor')
            
            logger.debug(f"Retrieved {len(items)} images from post {post_id}")
            
            return {
                "items": items,
                "nextCursor": next_cursor
            }
            
        except Exception as e:
            logger.error(f"Error fetching images from post {post_id}: {e}")
            return {"items": [], "nextCursor": None}
    
    def get_all_images_in_post(self, post_id: str) -> list[str]:
        """Get all images in a post by handling pagination."""
        all_images = []
        cursor = None
        
        while True:
            result = self.get_images_in_post(post_id, cursor)
            if not result or not result.get("items"):
                break
                
            all_images.extend(result.get("items", []))
            cursor = result.get("nextCursor")
            
            if not cursor:
                break
                
            logger.debug(f"Retrieved {len(result['items'])} images, continuing with next page")
        
        logger.info(f"Retrieved a total of {len(all_images)} images from post {post_id}")
        return all_images
    
    def get_image_details(self, image_id: str) -> Optional[dict]:
        """Get detailed information about an image or video."""
        logger.info(f"Fetching details for media ID: {image_id}")
        
        # Create request data
        request_data = {
            "json": {
                "id": int(image_id),
                "authed": True
            }
        }
        
        # Encode parameters
        encoded_input = quote(json.dumps(request_data, separators=(',', ':')))
        url = f"{self.BASE_URL}/image.get?input={encoded_input}"
        
        try:
            # Make direct request with just the authorization header
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            
            return result.get("result", {}).get("data", {}).get("json")
        except Exception as e:
            logger.error(f"Error fetching image details {image_id}: {e}")
            return None
    
    def get_image_generation_data(self, image_id: str) -> Optional[dict]:
        """Get generation data for an image (prompts, models used, etc.)."""
        logger.info(f"Fetching generation data for media ID: {image_id}")
        
        # Create request data
        request_data = {
            "json": {
                "id": int(image_id),
                "authed": True
            }
        }
        
        # Encode parameters
        encoded_input = quote(json.dumps(request_data, separators=(',', ':')))
        url = f"{self.BASE_URL}/image.getGenerationData?input={encoded_input}"
        
        try:
            # Make direct request with just the authorization header
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            
            return result.get("result", {}).get("data", {}).get("json")
        except Exception as e:
            logger.error(f"Error fetching generation data {image_id}: {e}")
            return None
    
    def get_image_tags(self, image_id: str) -> list:
        """Get tags for an image."""
        logger.info(f"Fetching tags for media ID: {image_id}")
        
        # Create request data
        request_data = {
            "json": {
                "id": int(image_id),
                "type": "image",
                "authed": True
            }
        }
        
        # Encode parameters
        encoded_input = quote(json.dumps(request_data, separators=(',', ':')))
        url = f"{self.BASE_URL}/tag.getVotableTags?input={encoded_input}"
        
        try:
            # Make direct request with just the authorization header
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()
            
            return result.get("result", {}).get("data", {}).get("json")
        except Exception as e:
            logger.error(f"Error fetching tags {image_id}: {e}")
            return []

#endregion CivitaiAPI

def extract_metadata(api : CivitaiAPI, image_data: dict):
    """Extract metadata from image data and related API responses."""
    image_id = image_data.get("id")
    
    # Basic metadata
    metadata = {
        "id": image_id,
        "name": image_data.get("name"),
        "width": image_data.get("width"),
        "height": image_data.get("height"),
        "mimeType": image_data.get("mimeType"),
        "hash": image_data.get("hash"),
        "nsfw_level": image_data.get("nsfwLevel"),
        "created_at": image_data.get("createdAt"),
        "published_at": image_data.get("publishedAt"),
        "url": image_data.get("url"),
        "user": None,
        "stats": None,
        "generation_data": None,
        "tags": []
    }
    
    # Add user info if available
    if "user" in image_data and image_data["user"]:
        metadata["user"] = {
            "id": image_data["user"].get("id"),
            "username": image_data["user"].get("username")
        }
    
    # Add stats if available
    if "stats" in image_data and image_data["stats"]:
        metadata["stats"] = image_data["stats"]
    
    # Fetch additional metadata
    try:
        # Get generation data (prompts, models used, etc.)
        gen_data = api.get_image_generation_data(image_id)
        if gen_data:
            metadata["generation_data"] = gen_data
            
            # Extract prompts if available
            if gen_data.get("meta") and "prompt" in gen_data["meta"]:
                metadata["prompt"] = gen_data["meta"]["prompt"]
            if gen_data.get("meta") and "negativePrompt" in gen_data["meta"]:
                metadata["negative_prompt"] = gen_data["meta"]["negativePrompt"]
            
            # Extract model information if available
            if gen_data.get("resources"):
                metadata["models"] = gen_data["resources"]
        
        # Get tags
        tags = api.get_image_tags(image_id)
        if tags:
            metadata["tags"] = [{"id": tag.get("id"), "name": tag.get("name")} for tag in tags]
    
    except Exception as e:
        logger.error(f"Error fetching additional metadata for media {image_id}: {e}")
    
    return metadata

def create_collection_metadata(api : CivitaiAPI, collection_id: str, images_metadata: list):
    """Create a metadata object for a collection."""
    collection = api.get_collection_by_id(collection_id)
    if not collection:
        logger.error(f"Failed to get collection data for ID: {collection_id}")
        return {
            "id": collection_id,
            "name": f"Collection-{collection_id}",
            "media_count": len(images_metadata),
            "media": images_metadata
        }
    
    # Extract collection data from the response
    collection_data = collection.get("collection", {})
    
    collection_meta = {
        "id": collection_data.get("id", collection_id),
        "name": collection_data.get("name", f"Collection-{collection_id}"),
        "description": collection_data.get("description", ""),
        "type": collection_data.get("type"),
        "nsfw": collection_data.get("nsfw"),
        "nsfwLevel": collection_data.get("nsfwLevel"),
        "created_at": collection_data.get("createdAt"),
        "user": {
            "id": collection_data.get("user", {}).get("id"),
            "username": collection_data.get("user", {}).get("username")
        },
        "media_count": len(images_metadata),
        "media": images_metadata
    }
    
    return collection_meta