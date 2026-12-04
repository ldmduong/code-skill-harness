# Internal API documentation

Update the project's source of truth when the API contract changes. Use OpenAPI or the existing documentation format when available. Include the endpoint's purpose, authentication and permissions, important request fields, success response, documented failures, and a sanitized call example.

Use this template for Markdown documentation when the project has no template:

````markdown
### POST /users

**Purpose**: Create a user.

**Authorization**: A bearer token with the `users:write` permission is required.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `email` | string | Yes | Email address for the new user. |

**Request example**

```json
{"email": "alex@example.test"}
```

**Success response (201 Created)**

```json
{"id": "user_123", "email": "alex@example.test"}
```

| Status | When it occurs |
| --- | --- |
| 400 | The email is missing or invalid. |
| 401 | The caller is unauthenticated. |
| 403 | The caller lacks the required permission. |
| 409 | The email is already in use. |

**Call example**

```bash
curl -X POST https://api.example.test/users \
  -H "Authorization: Bearer $BACKEND_EXAMPLE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"email":"alex@example.test"}'
```
````

Use the actual statuses and fields for the endpoint being documented. Keep request and response examples consistent with the contract and with the tests.
