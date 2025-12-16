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


### 4. Modified the payment window

The data displayed in the payment window was well thought out, we just reframed a bit differently, to match the theme of the whole interface.

## What could have been done better?

### 1. Inventory management flow

The inventory management flow was not described or specified in the design document. Some assumptions and implementation decisions were therefore required to support basic inventory operations.

### 2. API versioning

API versioning was not specified in the design. While not a flaw, adding versioning would be a valuable improvement to support future changes in a backward-compatible way.

### 3. Order payment flow

Instead of having to navigate Modify Order → Payment, we took liberty to simplify and add different section to instantly proceed to payment, this is more intuitive and requires less clicks.

### 4. Changed the Tip managment

Made the “Tip” section more noticeable and added default percentages to provide a quick selection to encourage clients to leave a tip.

## Visual Comparisons

### Client payment window
![](https://github.com/user-attachments/assets/2baee580-37dd-4ae7-992b-a9e05cfe0e18)
*Wireframe of the payment window*
![](https://github.com/user-attachments/assets/32d9eb8d-0ed5-45a7-82de-6a2194f6cbb8)
*Actual payment window*
