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

### 5. Business creation bootstrap problem

To create a business, an owner id is required to be passed to the API. However, to create an owner, an employee (with an owner role) must be created with an id of an existing business. We have resolved this by allowing creation of an owner without a business id and assigning one to the owner when creating a business.

### 6. Discount codes

It was also not explicitly specified whether the business discount codes should be globally unique (only one code for all businesses) or not. We have decided to implement discount codes as locally unique.

### 7. Missing HTTP responses

Some HTTP responses (mostly 400 or 404) were not explicitly defined in the API specification. In these cases, we added the missing responses to the implementation to accurately reflect real behavior and ensure correct error handling.

### 8. Optional non-nullable API fields

In the API specification, some fields were not listed as required but were also not marked as nullable (e.g. website, vatCode, postalCode). To resolve inconsistency, we updated these fields to be nullable where appropriate.

### 9. businessId vs business_id

Changed parameter names from business_id to businessId to align with others

## What could have been done better?

### 1. Inventory management flow

The inventory management flow was not described or specified in the design document. Some assumptions and implementation decisions were therefore required to support basic inventory operations.

### 2. Business info management flow

While the business endpoints were specified, the wireframe and flow were not defined. As with the inventory management flow, some assumptions and implementation decisions were required.

### 3. API versioning

API versioning was not specified in the design. While not a flaw, adding versioning would be a valuable improvement to support future changes in a backward-compatible way.

### 4. Order payment flow

Instead of having to navigate Modify Order → Payment, we took liberty to simplify and add different section to instantly proceed to payment, this is more intuitive and requires less clicks.

### 5. Changed the Tip managment

Made the “Tip” section more noticeable and added default percentages to provide a quick selection to encourage clients to leave a tip.

### 6. OrderItem handling

In the specification, order items do not have their own endpoints, meaning they would be fully static. We worked around it by using a modified inventory flow for item creation, however, since inventory items do not share the same fields as order items it caused some issues. Most likely a separate product endpoint should have been present from which order item fields would be derived.

## Visual Comparisons

### Client payment window
![](https://github.com/user-attachments/assets/2baee580-37dd-4ae7-992b-a9e05cfe0e18)
*Wireframe of the payment window*
![](https://github.com/user-attachments/assets/32d9eb8d-0ed5-45a7-82de-6a2194f6cbb8)
*Actual payment window*

## What was done well

### 1. Specification

Overall specification was very detailed and it was clear what had to be done. It also adhered to OpenAPI standards and syntax which allowed to use frontend api generation tools to simplify workflow.

### 2. Wireframes

Wireframes did a good job at clearing up any misunderstandings. They were also nice to have for preliminary frontend design, though it was later changed.

# EVALUATION: 9
