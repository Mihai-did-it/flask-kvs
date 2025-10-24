# Flask Key-Value Store

A small, stateless HTTP key–value store built with Flask.  
It supports creating, reading, updating, and deleting keys via RESTful endpoints.  
The app can also run as a forwarding node, automatically proxying all requests to a designated primary instance.

## Overview
This project was made to learn how distributed systems communicate over HTTP.  
Each instance of the server exposes a `/kvs/<key>` interface for CRUD operations and supports a forwarding mechanism using the `FORWARDING_ADDRESS` environment variable.

When `FORWARDING_ADDRESS` is set, all incoming requests are transparently forwarded to the primary server, keeping the behavior consistent across replicas.

## Endpoints

### `PUT /kvs/<key>`
- **Body:** `{ "value": <string> }`
- **Responses:**
  - `201 Created` – Key added  
    `{ "result": "created" }`
  - `200 OK` – Key replaced  
    `{ "result": "replaced" }`
  - `400 Bad Request` – Missing value or key too long  
    `{ "error": "PUT request does not specify a value" }`

### `GET /kvs/<key>`
- **Responses:**
  - `200 OK` – Key found  
    `{ "result": "found", "value": <string> }`
  - `404 Not Found` – Key missing  
    `{ "error": "Key does not exist" }`

### `DELETE /kvs/<key>`
- **Responses:**
  - `200 OK` – Key deleted  
    `{ "result": "deleted" }`
  - `404 Not Found` – Key missing  
    `{ "error": "Key does not exist" }`

### `GET|PUT|DELETE /kvs`
- **Always:**  
  `400 Bad Request` – `{ "error": "Key cannot be empty" }`

---

## Forwarding Behavior
Set the environment variable `FORWARDING_ADDRESS` to make the instance act as a forwarding node.

```bash
export FORWARDING_ADDRESS=127.0.0.1:8090