# Product Requirements Document (PRD)

## Product Name

Quantum Marketplace

## Document Purpose

This PRD defines the backend requirements for **Quantum Marketplace**, a mobile-first marketplace product where:

- **Users** interact through a **mobile app**
- **Admins** manage the platform through a **web app**

The purpose of this document is to help engineering teams, AI coding tools, and product stakeholders build the backend systems, APIs, permissions, and business logic needed for the product.

---

# 1. Product Overview

Quantum Marketplace allows users to create and join small, code-based marketplaces. Each marketplace is owned by one user and can have many buyers. Marketplace owners post products or order windows, while buyers place orders within the marketplace.

The product is designed for community commerce and group ordering use cases such as:

- food pre-orders
- local produce sales
- small shop distribution
- campus or neighborhood buying groups
- limited-time order collection

Examples:

- “Beans available from 6:00 AM to 7:00 AM”
- “Fresh fish available today only”
- “Order lunch before 11:30 AM”

---

# 2. Product Goals

## Primary Goals

1. Enable users to create and join private marketplaces using unique codes.
2. Allow marketplace owners to post products and manage buyers.
3. Allow buyers to place visible or hidden orders.
4. Support time-limited order windows.
5. Automatically generate order summaries when a timed order closes.
6. Give admins oversight and moderation capabilities through a web dashboard.

## Secondary Goals

1. Keep onboarding simple using phone number or email authentication.
2. Support communication between owners and buyers.
3. Build a scalable backend that can support many marketplaces per user.
4. Maintain privacy options for buyers while preserving owner visibility.

---

# 3. User Types

## 3.1 Mobile App User

A user can play multiple roles depending on the marketplace:

- **Owner**: A user who creates a marketplace
- **Buyer**: A user who joins a marketplace

A single user can:

- create up to 5 marketplaces
- join multiple marketplaces
- be an owner in one marketplace and a buyer in another

## 3.2 Admin (Web App)

An admin manages the platform from a web interface and is responsible for:

- user moderation
- marketplace moderation
- dispute investigation
- marketplace deletion if needed
- viewing reports, activity, and flagged content

---

# 4. Core User Stories

## 4.1 Authentication

As a new user, I want to sign up using my full name, phone number, email, and password so that I can use the app.

As an existing user, I want to log in with either my phone number or email and password so that I can access my account easily.

## 4.2 Marketplace Creation and Joining

As a user, I want to create a marketplace by providing a marketplace name, what is being sold, and terms and conditions so that other users can join and buy from me.

As a marketplace owner, I want the system to generate a unique code for my marketplace so that I can share it with others.

As a user, I want to join a marketplace using its unique code so that I can buy items there.

As a user, I want to join multiple marketplaces so that I can buy from different owners.

As a user, I want to create no more than 5 marketplaces so that the system can enforce fair usage.

## 4.3 Owner Actions

As a marketplace owner, I want to post products with pictures and descriptions so that buyers can see what I am selling.

As a marketplace owner, I want to create timed sales windows so that buyers know when they can place orders.

As a marketplace owner, I want to set payment rules such as:

- cash or mobile money (MoMo)
- pay before delivery or pay after delivery
  so that buyers know how payment works.

As a marketplace owner, I want to ban or unban buyers so that I can manage abusive or unwanted participants.

As a marketplace owner, I want to delete my marketplace so that I can close it when I no longer want to operate it.

As a marketplace owner, I want to contact buyers using call or WhatsApp so that I can coordinate orders.

## 4.4 Buyer Actions

As a buyer, I want to place an order on a product or sale post so that I can buy items in the marketplace.

As a buyer, I want to choose whether my order details are visible to everyone or hidden from other buyers so that I can control my privacy.

As a buyer, I want to leave a marketplace so that I stop participating in it.

## 4.5 Order Summary

As a marketplace owner, I want a timed order to close automatically when the time window ends so that no more orders can be placed.

As a marketplace owner and buyer, I want a summary posted after the order window closes so that I can see who placed orders.

As a buyer who chose hidden order mode, I want the public summary to hide my order contents while still showing that I placed an order.

As an owner, I want to see the full order contents for all buyers, including hidden orders, so that I can fulfill them correctly.

---

# 5. Functional Requirements

## 5.1 Authentication and Account Management

### Requirements

- Users must be able to register with:
  - full name
  - phone number
  - email
  - password
- Users must be able to log in using either:
  - phone number + password
  - email + password
- Phone number and email must both be unique.
- Passwords must be securely hashed.
- Users must be able to reset forgotten passwords.
- Users should verify phone number and/or email.

### Suggested Product Improvement

Because phone numbers are central to calling and WhatsApp contact, phone verification by One-Time Password (OTP) should be strongly considered.

---

## 5.2 Marketplace Management

### Create Marketplace

A user can create a marketplace if they have created fewer than 5 active marketplaces.

Required fields:

- marketplace name
- category or what is being sold
- terms and conditions

System behavior:

- generate a unique marketplace code
- assign creator as owner
- mark marketplace as active

### Join Marketplace

To join a marketplace:

- user enters marketplace code
- system validates code
- system checks that user is not banned
- system creates membership as buyer

### Leave Marketplace

- Buyers can leave marketplaces they joined.
- Owners cannot leave their own marketplace unless ownership transfer is supported in the future.
- If the product should remain simple in version 1, marketplace ownership transfer should not be supported initially.

### Delete Marketplace

- Owners can delete their own marketplace.
- Deletion should ideally be **soft delete**, not permanent delete, so that records remain available for admin review and audit logs.

### Ban / Unban Buyers

Owners can:

- ban buyers from their marketplace
- unban previously banned buyers

When banned:

- buyer cannot view or interact in that marketplace
- buyer cannot place new orders
- buyer cannot rejoin unless unbanned

---

## 5.3 Marketplace Roles and Permissions

### Owner Permissions

Owners can:

- create marketplace
- edit marketplace details
- delete marketplace
- create product posts
- create timed sales or order windows
- view all orders including hidden ones
- ban or unban buyers
- contact buyers via phone number
- see order summaries

### Buyer Permissions

Buyers can:

- join marketplace
- view marketplace content
- place orders
- choose order visibility
- leave marketplace
- view public summaries

### Admin Permissions

Admins can:

- view all users
- view all marketplaces
- view reports and moderation logs
- suspend or deactivate users
- deactivate or remove marketplaces
- review banned-user actions
- review order activity if needed for disputes

---

## 5.4 Product Posts and Sale Posts

Owners can create posts representing an item or offer for sale.

### Post Types

The backend should support at least two types:

1. **Standard listing**
   - item remains open until manually closed or deleted
2. **Timed order window**
   - item is available only between a start time and end time
   - order collection automatically closes at end time
   - summary is generated automatically at close

### Post Fields

Suggested fields:

- title
- description
- images
- price information (optional or required depending on product style)
- payment method
- payment timing
- order start time (optional)
- order end time (optional)
- visibility status
- marketplace ID
- owner ID

### Payment Method Options

- cash
- mobile money (MoMo)
- both

### Payment Timing Options

- before receiving product
- after receiving product
- flexible / owner decides later (optional future enhancement)

---

## 5.5 Orders

Buyers can place orders against a sale post.

### Order Requirements

An order should capture:

- buyer identity
- sale post
- order details
- order visibility preference
- timestamp
- order status

### Order Visibility Modes

1. **Visible order**
   - owner can see full contents
   - other buyers can see buyer name and order contents
2. **Hidden order**
   - owner can see full contents
   - other buyers can only see: “{Buyer Name} has placed an order”

### Suggested Improvement: Structured vs Free-Text Orders

The product should decide whether orders are:

1. **free-text only** for version 1
   - simple to build
   - buyers type what they want
2. **structured order items** for version 2
   - supports quantity, price, totals, and analytics better

Recommended approach:

- Version 1: support free-text order notes plus optional amount field
- Version 2: add line items, quantities, units, and totals

Example V1 order content:

- “Beans 15 cedis, plantain 10 cedis, 1 egg”

### Order Statuses

Suggested statuses:

- pending
- confirmed
- fulfilled
- cancelled
- expired

Even if not all statuses are exposed in version 1, they should exist in the backend model because they will be useful later.

---

## 5.6 Timed Orders, Auto-Closing and Manual Order Closure

For timed sale posts:

- owner sets start time and end time
- buyers can only place orders within active time window
- at end time, backend closes ordering automatically
- after closing, backend generates summary post

Manual Order Closure

1. Owners can manually close an active order post at any time.
2. When an owner manually closes an order, the system generates a summary using the **same process and privacy rules** as time-constrained order closure.
3. After manual closure, no new orders can be placed.
4. In the summary:
   - visible orders show buyer name and order contents
   - hidden orders show only: “{Buyer Name} has placed an order”
   - the owner still sees full hidden order contents
5. The summary should record whether closure was **manual** or **automatic**

### Summary Generation Rules

When order window closes, the system posts a summary in the marketplace.

#### Public Summary

For visible orders:

- show buyer name and order contents

For hidden orders:

- show buyer name and generic message only
- example: “Esi has placed an order”

#### Owner View Summary

Owner sees full details for all orders, including hidden ones.

### Suggested Improvement

The summary should include:

- total number of buyers who ordered
- total number of orders
- list of visible orders
- list of hidden-order placeholders
- close timestamp
- close type (manual or automatic)

Optional future enhancement:

- aggregate totals per product if structured order items are introduced

---

## 5.7 Communication

Owners can contact buyers using the phone number the buyer registered with.

### Supported Contact Actions

From the mobile app or web admin tools, the system may expose:

- call action
- WhatsApp action

### Important Technical Note

The backend usually does not place calls or send WhatsApp messages directly unless integrated with external services. In version 1, the backend only needs to expose the buyer’s phone number to authorized owners and the mobile app can trigger phone or WhatsApp deep links.

### Privacy Rule

Only the owner of a marketplace should see phone numbers of buyers within that marketplace.

---

# 6. Admin Web App Requirements

The admin system should provide oversight of the platform.

## Admin Features

- Admin login
- View list of users
- View list of marketplaces
- Search users and marketplaces
- View marketplace details
- View members of each marketplace
- View reports, bans, and moderation events
- Suspend users
- Deactivate marketplaces
- Review deleted marketplaces
- Review order and activity logs for dispute handling

## Suggested Admin Enhancements

- dashboard metrics
- total users
- total marketplaces
- active marketplaces
- total orders placed today
- banned users count
- flagged marketplaces count

---

# 7. Non-Functional Requirements

## Performance

- APIs should respond quickly under normal traffic.
- Marketplace joins and order submissions should feel real-time or near real-time.

## Scalability

- The backend should support growing numbers of:
  - users
  - marketplaces
  - posts
  - orders

## Security

- Password hashing required
- Auth tokens required
- Role-based access control required
- Owners should access only data in their marketplaces
- Buyers should not access hidden order details from other buyers
- Admin endpoints should be fully protected

## Reliability

- Timed order closing must be dependable.
- Summary generation must not fail silently.
- Background jobs should be retriable.

## Auditability

- Important actions should be logged:
  - marketplace creation
  - join/leave actions
  - bans/unbans
  - marketplace deletion
  - post creation/deletion
  - order creation/cancellation
  - timed order close and summary generation
  - manual order close and summary generation

---

# 8. Recommended Backend Architecture

## Suggested Services / Modules

1. **Authentication Service**

   - registration
   - login
   - password reset
   - OTP verification

2. **User Service**

   - profile data
   - contact details
   - account status

3. **Marketplace Service**

   - marketplace creation
   - code generation
   - membership
   - roles
   - bans

4. **Post Service**

   - product posts
   - sale windows
   - image handling

5. **Order Service**

   - order placement
   - visibility control
   - summaries
   - order status

6. **Notification Service**

   - push notifications
   - reminders before timed orders close
   - join confirmations
   - order confirmations

7. **Admin Service**

   - moderation
   - analytics
   - reporting

8. **Scheduler / Background Jobs**

   - close timed orders automatically
   - generate summaries
   - send reminders

---

# 9. Suggested Data Model

## 9.1 Users

Fields:

- id
- full\_name
- phone\_number
- email
- password\_hash
- phone\_verified
- email\_verified
- status (active, suspended, deleted)
- created\_at
- updated\_at

## 9.2 Marketplaces

Fields:

- id
- owner\_id
- name
- category\_or\_goods
- terms\_and\_conditions
- unique\_code
- status (active, deleted, suspended)
- created\_at
- updated\_at
- deleted\_at (nullable)

## 9.3 Marketplace Memberships

Fields:

- id
- marketplace\_id
- user\_id
- role (owner, buyer)
- status (active, left, banned)
- joined\_at
- left\_at (nullable)
- banned\_at (nullable)

## 9.4 Sale Posts

Fields:

- id
- marketplace\_id
- owner\_id
- post\_type (standard, timed)
- title
- description
- image\_urls
- payment\_method (cash, momo, both)
- payment\_timing (before, after)
- start\_time (nullable)
- end\_time (nullable)
- status (draft, active, closed, deleted)
- created\_at
- updated\_at

## 9.5 Orders

Fields:

- id
- marketplace\_id
- post\_id
- buyer\_id
- order\_text
- visibility (public, hidden)
- status (pending, confirmed, fulfilled, cancelled, expired)
- created\_at
- updated\_at

## 9.6 Summary Posts

Fields:

- id
- marketplace\_id
- source\_post\_id
- summary\_content\_public
- summary\_content\_owner
- generated\_at

## 9.7 Admins

Fields:

- id
- name
- email
- password\_hash
- role
- status
- created\_at

## 9.8 Audit Logs

Fields:

- id
- actor\_type (user, admin, system)
- actor\_id
- action
- entity\_type
- entity\_id
- metadata\_json
- created\_at

---

# 10. Key Business Rules

1. A user can create at most **5 active marketplaces**.
2. A marketplace has exactly **one owner** in version 1.
3. A user can join multiple marketplaces.
4. A user cannot join the same marketplace twice as an active member.
5. A banned user cannot rejoin or place orders in that marketplace.
6. Only owners can create posts in their marketplaces.
7. Only buyers and owners inside a marketplace can view that marketplace’s content.
8. Only owners can see full contents of hidden orders.
9. Timed orders close automatically when the end time is reached.
10. Once an order is closed, whether automatically or manually, no new orders can be placed.
11. Marketplace deletion should be soft delete in the backend.
12. Admins can override platform content when moderation is required.

---

# 11. Suggested API Surface

## Auth

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/forgot-password`
- `POST /auth/reset-password`
- `POST /auth/verify-phone`
- `POST /auth/verify-email`

## Users

- `GET /me`
- `PATCH /me`
- `GET /me/marketplaces`

## Marketplaces

- `POST /marketplaces`
- `GET /marketplaces/:id`
- `PATCH /marketplaces/:id`
- `DELETE /marketplaces/:id`
- `POST /marketplaces/join`
- `POST /marketplaces/:id/leave`
- `GET /marketplaces/:id/members`
- `POST /marketplaces/:id/ban/:userId`
- `POST /marketplaces/:id/unban/:userId`

## Posts

- `POST /marketplaces/:id/posts`
- `GET /marketplaces/:id/posts`
- `GET /posts/:postId`
- `PATCH /posts/:postId`
- `DELETE /posts/:postId`
- `POST /posts/:postId/close`

## Orders

- `POST /posts/:postId/orders`
- `GET /posts/:postId/orders`
- `GET /posts/:postId/orders/owner-view`
- `PATCH /orders/:orderId`
- `DELETE /orders/:orderId`

## Summaries

- `GET /posts/:postId/summary`

## Admin

- `POST /admin/login`
- `GET /admin/users`
- `GET /admin/marketplaces`
- `GET /admin/marketplaces/:id`
- `POST /admin/users/:id/suspend`
- `POST /admin/marketplaces/:id/deactivate`
- `GET /admin/audit-logs`

---

# 12. Notifications and Events

## Recommended Notifications

- successful registration
- joined marketplace
- buyer placed order
- timed order will close soon
- timed order closed
- summary generated
- user banned or unbanned

## Suggested Event Triggers

- `marketplace.created`
- `marketplace.joined`
- `marketplace.left`
- `marketplace.deleted`
- `buyer.banned`
- `buyer.unbanned`
- `post.created`
- `post.closed`
- `post.manually_closed`
- `order.placed`
- `summary.generated`

---

# 13. Edge Cases and Clarifications

These are important product decisions that should be clarified early.

## 13.1 What happens if the owner is also listed as a member?

Recommendation:

- owner should automatically be a marketplace member with role = owner

## 13.2 Can buyers edit or cancel orders?

Recommendation:

- yes, but only while the order is still open
- once closed, whether manually or automatically, orders become locked

## 13.3 Can owners edit posts after orders have started?

Recommendation:

- yes, but major edits should be limited after orders exist
- time window changes should be audited

## 13.4 What happens to posts and orders when a marketplace is deleted?

Recommendation:

- marketplace becomes inaccessible to users
- data remains in backend for audit and admin review

## 13.5 Can a banned user still see old content?

Recommendation:

- no, once banned, access to that marketplace is revoked

## 13.6 How are images stored?

Recommendation:

- use object storage and save URLs in the backend

## 13.7 Can a marketplace code expire?

Recommendation:

- in version 1, marketplace codes should remain stable unless the owner regenerates them
- add optional “regenerate code” feature later for security

---

# 14. Suggested MVP Scope

## Include in MVP

- user registration and login
- phone/email login
- marketplace creation
- marketplace unique code generation
- join marketplace by code
- 5-marketplace creation limit per user
- owner and buyer roles
- create posts with images and descriptions
- timed order windows
- manual order closing by owners
- place orders
- hidden vs visible order option
- ban and unban buyers
- leave marketplace
- delete marketplace
- public and owner-specific order summaries
- admin web app basic moderation features

## Defer to Later Versions

- ownership transfer
- multi-owner marketplaces
- in-app payments
- analytics dashboards for owners
- structured cart and line items
- ratings and reviews
- dispute workflows
- WhatsApp Business integration
- advanced search and recommendations

---

# 15. Technical Recommendations for OpenCode / AI Code Generation

To improve implementation quality, engineering should define:

## Backend Stack Suggestion

- API framework: FastAPI, NestJS, or Django REST Framework
- database: PostgreSQL
- cache / queue: Redis
- background jobs: Celery, RQ, BullMQ, or equivalent
- object storage: S3-compatible storage
- auth: JWT with refresh tokens

## Important Backend Patterns

- role-based access control (RBAC)
- soft deletes
- audit logging
- idempotent background jobs for summary generation
- strong validation on join codes and order windows
- pagination for posts, members, and orders

## Important AI Coding Prompt Advice

When using OpenCode or another AI coding tool, request implementation in this order:

1. database schema
2. auth module
3. marketplace module
4. membership and permissions module
5. post module
6. order module
7. scheduler for timed closures
8. admin module
9. tests
10. API documentation

---

# 16. Suggested Success Metrics

## Product Metrics

- number of registered users
- number of active marketplaces
- average marketplaces joined per user
- number of orders placed per day
- percentage of timed posts that receive at least one order
- number of deleted or banned marketplaces

## Operational Metrics

- order submission success rate
- timed summary generation success rate
- API latency
- login success rate
- join-by-code success rate

---

# 17. Risks and Mitigations

## Risk: Privacy confusion around hidden orders

Mitigation:

- clearly explain hidden vs visible order mode in the app UI

## Risk: Timed jobs fail and summaries are not generated

Mitigation:

- use reliable job queue and retry logic
- store closure jobs in database-backed scheduler if possible

## Risk: Marketplace abuse or spam

Mitigation:

- admin moderation tools
- reporting system in future version
- marketplace creation limit already helps reduce abuse

## Risk: Phone number misuse

Mitigation:

- restrict phone visibility to owners only within relevant marketplaces
- require phone verification

---

# 18. Open Questions

These should be resolved before development begins:

1. Should buyers be able to edit or cancel orders after submission?
2. Owners should be able to manually close active posts before the deadline, and closure should trigger the same summary flow as timed closure.
3. Should marketplace codes be permanent or regenerable?
4. Should there be push notifications for order deadline reminders?
5. Should buyers see each other’s phone numbers? Recommended answer: no.
6. Should owners see buyer email addresses, or only phone numbers? Recommended answer: only phone numbers.
7. Should product pricing be mandatory in all posts?
8. Should orders support images or only text in version 1?

---

# 19. Final Recommendation

Quantum Marketplace should be built as a **role-based, marketplace-centric ordering platform** with strong privacy controls, reliable timed-order automation, and a simple but scalable backend.

The best version 1 strategy is:

- keep the user experience simple
- use code-based marketplace joining
- allow flexible free-text orders
- add hidden-order privacy
- automate timed sale closure and summaries
- preserve data through soft deletes and audit logs

This gives a strong MVP that can later expand into structured ordering, payments, analytics, and richer moderation.

---

# 20. Builder Handoff Summary

If this PRD is used as input to an AI coding assistant or engineering team, the backend must support:

- authentication
- user and admin roles
- marketplace creation and joining by code
- role-based permissions
- product posting
- timed order windows
- hidden/public orders
- owner visibility into all orders
- automatic summary generation
- bans, leaves, and soft deletion
- admin moderation and auditing

