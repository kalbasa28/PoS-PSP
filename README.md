# Provided design document feedback (team FourPointFive)

## What was done differently from the provided design document?

### 1. Token versioning for login invalidation

A token_version field was added to the employees table, although it is not included in the OpenAPI specification. Without this, we couldn’t find a reliable way to make the logout endpoint actually invalidate an existing JWT bearer token.
With token versioning, the version is stored in the JWT at authentication time. On logout, the version is incremented, which automatically invalidates all previously issued tokens.

### 2. Fetching available items before order creation

The initial OpenAPI specification does not provide a way to fetch available items—items can only be accessed after an order is created. This limitation blocked the ability to build a select/search box in the UI showing available items and their quantities.

To resolve this:

Product name and price are now stored directly on the ItemInventory model rather than on OrderItem, allowing access before any order exists.

A new /orders/items endpoint was added to list available items directly from ItemInventory, instead of inferring availability from order history.

Filtering and pagination are supported to handle large datasets efficiently on the backend.

For the similar reason, the tax field was also added to the item_inventory table.

### 3. Naming consistency in the OpenAPI specification

There was a minor inconsistency in naming conventions within the OpenAPI file. Most fields use camelCase, but some parameters and properties were defined using snake_case.
For consistency and because the field is used on the frontend, business_id was standardized to businessId.

## What could have been done better?

### 4. Inventory management flow

The inventory management flow was not described or specified in the design document. Some assumptions and implementation decisions were therefore required to support basic inventory operations.

### 5. API versioning

API versioning was not specified in the design. While not a flaw, adding versioning would be a valuable improvement to support future changes in a backward-compatible way.
