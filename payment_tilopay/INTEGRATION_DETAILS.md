# TiloPay Payment Provider Integration for Odoo

This module implements the **TiloPay** payment gateway for Odoo, adhering to professional standards and TiloPay's API v1 documentation.

## 1. Features

### Core Payment Flow

- **Secure Redirection**: Uses a hybrid redirect approach. It attempts to open TiloPay in a new tab automatically to prevent popup blockers, while offering a clear "Open Payment Gateway" button as a fallback.
- **Smart Billing Data**: Automatically cleans and formats customer data (Phone +506, constrained address length) to pre-fill the TiloPay checkout form, improving user conversion rates.
- **Currency Support**: Restricted to **CRC** (Costa Rican Colón) and **USD** (US Dollar).

### Advanced Management

- **Transactions**: Stores the unique `tilopay-transaction` ID as the `provider_reference` for easy reconciliation.
- **Status Synchronization**: Includes a **"Sync TiloPay Status"** button on the transaction form. If a user abandons the flow after paying, the admin can manually pull the status ("Paid" or "Failed") from TiloPay API to update the order.
- **Refunds**: Full support for refunds directly from Odoo. You can issue full or partial refunds from the Sales Order or Invoice, which triggers the `processModification` API endpoint.

### Error Handling

- **Professional Messaging**: Translates technical error codes into user-friendly messages:
  - _Code 51_: "Declined due to insufficient funds."
  - _Code 82_: "Invalid CVV."
  - _Code 41/43_: "Card reported lost or stolen."
  - _General_: Hides internal codes (e.g., "330...") from the end user.

## 2. Configuration

1.  **Install the Module**: `payment_tilopay`.
2.  **Go to**: _Website > Configuration > Payment Providers > TiloPay_.
3.  **Credentials**:
    - **API User**: Provided by TiloPay.
    - **API Password**: Provided by TiloPay.
    - **API Key**: Provided by TiloPay.
4.  **State**: Set to _Test_ or _Enabled_.

## 3. Technical Implementation Details

### File Structure

- `models/payment_provider.py`: Handles API authentication (`login`), token management, and general API requests (`_tilopay_make_request`).
- `models/payment_transaction.py`:
  - `_get_specific_processing_values`: Prepares the payload (Customer info, OrderHash, etc.).
  - `_handle_feedback_data`: Processes the callback from TiloPay.
  - `_send_refund_request`: Logic for the `processModification` endpoint.
- `views/payment_tilopay_templates.xml`: The frontend redirect template with JS logic for new-tab opening.
- `views/payment_transaction_views.xml`: Adds the "Sync Status" button to the backend view.

### Key Workflows

#### A. Payment Request

1.  Odoo gathers the customer data (`partner_id`).
2.  Sanitizes the phone (adds `506` if missing for CR) and address (truncates to 100 chars).
3.  Sends a payload to the TiloPay redirect URL (or backend API) to initiate the transaction.

#### B. Callback Processing (`_handle_feedback_data`)

1.  Receives the response variables: `code`, `description`, `tilopay-transaction`.
2.  If `code == '1'`, the transaction is marked **Done**.
3.  If `wp_cancel == 'yes'`, the transaction is **Canceled**.
4.  Otherwise, it parses the error description and marks it as **Error**.

#### C. Refunds

1.  Triggered via Odoo's standard "Refund" wizard.
2.  Calls the `processModification` endpoint with `type: '2'` (Refund).
3.  Logs the operation and updates the transaction history in Odoo.

## 4. Dependencies

- **Python**: `requests` library is required (standard in Odoo).
- **Odoo Modules**: `payment`, `website_sale`.
