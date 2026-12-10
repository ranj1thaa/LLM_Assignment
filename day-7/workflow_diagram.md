# Day 7 - Customer Support Workflow

```mermaid
flowchart TD
    A([START]) --> B[Classify Ticket]

    B --> C{Category?}

    C -->|Order| D[Order Lookup]
    C -->|FAQ| E[FAQ Search]
    C -->|Other or error| J[Escalate to Human]

    D --> F[Draft Response]
    E --> F

    F --> G{Draft Successful?}

    G -->|Yes| H[Review Response]
    G -->|No| J

    H --> I{Review Decision?}

    I -->|PASS| K[Prepare Reply]
    I -->|REVISE, retries below 2| F
    I -->|FAIL or retries exhausted| J

    K --> L([END])
    J --> L
```

## Workflow state

- ticket
- category
- order_id
- order_info
- faq_context
- draft
- review_decision
- review_feedback
- retries
- error
- status
- logs

## Nodes

1. classify_ticket
2. lookup_order
3. search_faq
4. draft_reply
5. review_reply
6. prepare_reply
7. escalate_to_human

## Decisions

- route_after_classification
- route_after_draft
- route_after_review

## Error handling

- LLM calls retry up to 3 attempts with exponential backoff.
- Invalid classifications cause escalation.
- Draft failures cause escalation.
- Review failures cause escalation.
- Review can request a maximum of 2 revisions.
- All execution paths terminate at END.

```

```
