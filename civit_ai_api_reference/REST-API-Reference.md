# CivitAI REST API Reference

> Source: https://github.com/civitai/civitai/wiki/REST-API-Reference (retrieved May 9, 2025)

---

# Introduction
This article describes how to use the Civitai REST API. We are going to be describing the HTTP method, path, and parameters for every operation. The API will return the response status code, response headers, and a response body.

> This is still in active development and will be updated once more endpoints are made available for the public.

## Civitai API v1

### Authorization
To make authorized requests as a user you must use an API Key. You can generate an API Key from your [User Account Settings](https://civitai.com/user/account).

Once you have an API Key you can authenticate with either an Authorization Header or Query String.

Creators can require that people be logged in to download their resources. That is an option we provide but not something we require – it's entirely up to the resource owner.

Please see [the Guide to Downloading via API](https://education.civitai.com/civitais-guide-to-downloading-via-api/) for more details and open an issue if you are still having trouble downloading.

#### Authorization Header
You can pass the API token as a Bearer token using the `Authorization` header:

```
GET https://civitai.com/api/v1/models
Content-Type: application/json
Authorization: Bearer {api_key}
```

#### Query String
You can pass the API token as a query parameter using the `?token=` parameter:

```
GET https://civitai.com/api/v1/models?token={api_key}
Content-Type: application/json
```

---

# Endpoints

## Me
### GET /api/v1/me

- **Endpoint URL:** `https://civitai.com`
- **Query Parameters:** None
- **Response Fields:**
  - TODO

## Creators
### GET /api/v1/creators
- **Endpoint URL:** `https://civitai.com/api/v1/creators`
- **Query Parameters:**
  - `limit` (number, optional): Number of results per page (0-200, default 20, 0 = all)
  - `page` (number, optional): Page number
  - `query` (string, optional): Filter by username
- **Response Fields:**
  - `username` (string)
  - `modelCount` (number)
  - `link` (string)
  - `metadata.totalItems`, `metadata.currentPage`, `metadata.pageSize`, `metadata.totalPages`, `metadata.nextPage`, `metadata.prevPage`
- **Example:**
```json
{
  "items": [
    { "username": "Civitai", "modelCount": 848, "link": "https://civitai.com/api/v1/models?username=Civitai" },
    ...
  ],
  "metadata": {
    "totalItems": 46,
    "currentPage": 1,
    "pageSize": 3,
    "totalPages": 16,
    "nextPage": "https://civitai.com/api/v1/creators?limit=3&page=2"
  }
}
```

## Images
### GET /api/v1/images
- **Endpoint URL:** `https://civitai.com/api/v1/images`
- **Query Parameters:**
  - `limit` (number, optional): Results per page (0-200, default 100)
  - `postId`, `modelId`, `modelVersionId` (number, optional): Filter by post/model/version
  - `username` (string, optional): Filter by user
  - `nsfw` (boolean, optional): Filter by NSFW level
  - `sort` (enum, optional): Most Reactions, Most Comments, Newest
  - `period` (enum, optional): AllTime, Year, Month, Week, Day
  - `page` (number, optional): Page number
- **Response Fields:**
  - `id`, `url`, `hash`, `width`, `height`, `nsfw`, `nsfwLevel`, `createdAt`, `postId`, `stats.*`, `meta`, `username`, `metadata.*`
- **Example:**
```json
{
  "items": [
    { "id": 123, "url": "...", ... }
  ],
  "metadata": {
    "nextCursor": 456,
    "currentPage": 1,
    "pageSize": 1,
    "nextPage": "https://civitai.com/api/v1/images?limit=1&page=2"
  }
}
```

## Models
### GET /api/v1/models
- **Endpoint URL:** `https://civitai.com/api/v1/models`
- **Query Parameters:**
  - `limit` (number, optional): 1-100, default 100
  - `page` (number, optional)
  - `query`, `tag`, `username` (string, optional)
  - `types` (enum[], optional): Checkpoint, TextualInversion, Hypernetwork, etc.
  - `sort` (enum, optional): Highest Rated, Most Downloaded, Newest
  - `period` (enum, optional): AllTime, Year, Month, Week, Day
  - `favorites`, `hidden`, `primaryFileOnly`, `allowNoCredit`, `allowDerivatives`, `allowDifferentLicenses`, `nsfw`, `supportsGeneration` (various, optional)
- **Response Fields:**
  - `id`, `name`, `description`, `type`, `nsfw`, `tags`, `mode`, `creator.*`, `stats.*`, `modelVersions.*`, `metadata.*`
- **Example:**
```json
{
  "items": [
    { "id": 1102, "name": "...", ... }
  ],
  "metadata": {
    "totalItems": 3,
    "currentPage": 1,
    "pageSize": 3,
    "totalPages": 1
  }
}
```

### GET /api/v1/models/:modelId
- **Endpoint URL:** `https://civitai.com/api/v1/models/:modelId`
- **Response Fields:**
  - Same as above, but for a single model
- **Example:**
```json
{
  "id": 1102,
  "name": "...",
  "modelVersions": [ ... ]
}
```

### GET /api/v1/model-versions/:modelVersionId
- **Endpoint URL:** `https://civitai.com/api/v1/model-versions/:id`
- **Response Fields:**
  - `id`, `name`, `description`, `model.*`, `modelId`, `createdAt`, `downloadUrl`, `trainedWords`, `files.*`, `stats.*`, `images.*`
- **Example:**
```json
{
  "id": 1318,
  "name": "...",
  "model": { "name": "..." },
  "downloadUrl": "...",
  "images": [ ... ]
}
```

### GET /api/v1/model-versions/by-hash/:hash
- **Endpoint URL:** `https://civitai.com/api/v1/model-versions/by-hash/:hash`
- **Response Fields:**
  - Same as standard model-versions endpoint

## Tags
### GET /api/v1/tags
- **Endpoint URL:** `https://civitai.com/api/v1/tags`
- **Query Parameters:**
  - `limit` (number, optional): 1-200, default 20, 0 = all
  - `page` (number, optional)
  - `query` (string, optional)
- **Response Fields:**
  - `name`, `modelCount`, `link`, `metadata.*`
- **Example:**
```json
{
  "items": [
    { "name": "Pepe Larraz", "modelCount": 1, "link": "https://civitai.com/api/v1/models?tag=Pepe Larraz" },
    ...
  ],
  "metadata": {
    "totalItems": 200,
    "currentPage": 1,
    "pageSize": 3,
    "totalPages": 67,
    "nextPage": "https://civitai.com/api/v1/tags?limit=3&page=2"
  }
}
```

---

# TRPC API

## Collections

### GET /api/trpc/collection.getAllUser

Request example:

~~~
GET https://civitai.com/api/trpc/collection.getAllUser?input={"json":{"permissions":["ADD","ADD_REVIEW","MANAGE"],"type":"Image","authed":true}}
~~~

Response:

~~~js
{
  "result":
  {
    "data":
    {
      "json":
      [
				{
					"id": 12345,
					"name": "Collection 1 name",
					"description": "",
					"read": "Private",
					"userId": 555555,
					"write": "Private",
					"imageId": null,
					"type": "Image",
					"isOwner": true,
					"image": null,
					"tags": []
				},
				{
					"id": 54321,
					"name": "Collection 2 name",
					"description": "",
					"read": "Private",
					"userId": 55555,
					"write": "Private",
					"imageId": null,
					"type": "Image",
					"isOwner": true,
					"image": null,
					"tags": []
				}
      ],
      "meta":
      {
        "values":
        {
					"0.image": [
						"undefined"
					],
					"1.image": [
						"undefined"
					],
        }
      }
    }
  }
}
~~~

### GET /api/trpc/collection.getById

TODO: collection.getById


### GET /api/trpc/post.getInfinite

Request example:

~~~
GET
	https://civitai.com/api/trpc/post.getInfinite?input={"json":{"browsingLevel":24,"period":"AllTime","periodMode":"published","sort":"Newest","username":"<username>","followed":false,"draftOnly":false,"pending":true,"include":["cosmetics"],"excludedTagIds":[],"disablePoi":true,"disableMinor":true,"cursor":null,"authed":true},"meta":{"values":{"cursor":["undefined"]}}}
~~~

~~~json
{
	"result": {
		"data": {
			"json": {
				"nextCursor": null,
				"items": [
					{
						"id": <post_id>,
						"nsfwLevel": <nsfw_level>,
						"title": null,
						"publishedAt": "2026-02-27T06:27:05.571Z",
						"modelVersionId": null,
						"collectionId": null,
						"cursorId": "2026-02-27T06:27:05.571Z",
						"imageCount": 10,
						"user": {
							"id": <user_id>,
							"username": "<user_name>",
							"image": null,
							"deletedAt": null,
							"cosmetics": [],
							"profilePicture": null
						},
						"stats": {
							"postId": <post_id>,
							"commentCount": 0,
							"likeCount": 2,
							"dislikeCount": 0,
							"heartCount": 0,
							"laughCount": 0,
							"cryCount": 0,
							"collectedCount": 1
						},
						"images": [
							{
								"id": <image_id>,
								"userId": <user_id>,
								"name": "<some_hash>.jpeg",
								"url": "<url_id>",
								"nsfwLevel": <nsfw_level>,
								"width": 832,
								"height": 1216,
								"hash": "<hash>",
								"type": "image",
								"metadata": {
									"hash": "<hash>",
									"size": 146357,
									"width": 832,
									"height": 1216
								},
								"createdAt": "2026-02-27T06:27:01.594Z",
								"postId": <post_id>,
								"hasMeta": true,
								"hasPositivePrompt": true,
								"onSite": true,
								"remixOfId": null,
								"minor": false,
								"poi": false,
								"tagIds": [
									1,2,3
								]
							}
						],
						"cosmetic": null
					}
				]
			},
			"meta": {
				"values": {
					"nextCursor": [
						"undefined"
					],
					"items.0.publishedAt": [
						"Date"
					],
					"items.0.cursorId": [
						"Date"
					],
					"items.0.images.0.createdAt": [
						"Date"
					]
				}
			}
		}
	}
}
~~~


# Notes
- The download url uses a `content-disposition` header to set the filename correctly. Be sure to enable that header when fetching the download.
- If the creator of the asset requires authentication, you will need an API Key to download it.
- Paging and cursor-based pagination are both supported; use `metadata.nextPage` for next page of results.
- See the [official wiki](https://github.com/civitai/civitai/wiki/REST-API-Reference) for the most up-to-date details.

---

# Additional Links
- [REST API Reference](https://github.com/civitai/civitai/wiki/REST-API-Reference)
- [GitHub Source](https://github.com/civitai/civitai)
- [Guide to Downloading via API](https://education.civitai.com/civitais-guide-to-downloading-via-api/)
- [Civitai Home](https://civitai.com/)
- [Public REST API Reference](https://developer.civitai.com/docs/api/public-rest)
- [FAQ (me API)](https://developer.civitai.com/docs/getting-started/faq)