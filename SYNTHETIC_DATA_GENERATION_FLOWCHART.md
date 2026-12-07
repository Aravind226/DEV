# Synthetic Data Generation Flowchart

This flowchart documents the pipeline used to expand the final processed EV/RTO dataset from **1,300 to 7,000 rows** by appending **5,700 synthetic rows**.

```mermaid
flowchart TD
    %% Synthetic Data Generation Flowchart (Simplified with Detail)

    A([Start]) --> B[Load Original CSVs]
    B --> C[Compute Distributions from Real Data]
    C --> D[Initialize Counter = 0]
    D --> E{Counter less than 5700?}

    E -->|Yes| F[Generate One Synthetic Row]
    F --> F1[Select State weighted random]
    F1 --> F2[Generate RTO Name town suffix pool]
    F2 --> F3[Generate RTO Code prefix number unique]
    F3 --> F4[Generate Lat Lon centroid plus noise]
    F4 --> F5[Generate Registrations lognormal]
    F5 --> F6[Generate Latest_Month fraction of Total]
    F6 --> F7[Generate Charging Infrastructure zero or correlated]
    F7 --> F8[Tag Status = SYNTHETIC]
    F8 --> F9[Increment Counter]
    F9 --> E

    E -->|No| G[Verify All Invariants]
    G --> H[Append to All 3 Files]
    H --> I[Write Extracted CSVs]
    I --> J([End])

    %% Styling - normal colors
    style A fill:#d4edda,stroke:#333,stroke-width:2px
    style J fill:#f8d7da,stroke:#333,stroke-width:2px
    style E fill:#fff3cd,stroke:#333,stroke-width:2px
    style I fill:#d1ecf1,stroke:#333,stroke-width:2px
```

## What Happens Inside Each Synthetic Row (Steps F1-F8)

| Step | Action |
|------|--------|
| **F1** | Select a state using weighted random choice from all 36 states/UTs |
| **F2** | Generate an RTO name from a town pool plus a suffix (RTA, RTO Office, MVI Office, UO, DTO, ARTO), de-duplicated with a number |
| **F3** | Generate an RTO code using the state prefix plus an incrementing number, checked for uniqueness |
| **F4** | Generate latitude and longitude around the state centroid with Gaussian noise, clipped inside India bounds |
| **F5** | Generate registrations: Total from lognormal distribution, Pure as a fraction of Total, BOV equals Total minus Pure |
| **F6** | Generate Latest_Month: about 6 percent null, otherwise a fraction of Total |
| **F7** | Generate charging infrastructure: about 34 percent zero connectors/records, otherwise correlated with Total |
| **F8** | Tag the row with Status = SYNTHETIC so it stays distinguishable from real geocoded records |

## What "Verify All Invariants" Checks (Step G)

- Total = Electric_BOV + Pure_EV on all rows
- Latest_Month less than or equal to Total
- RTO codes unique across all rows
- Latitude and longitude inside India bounds
- Zero-charging rate about 34 percent

## Pipeline Summary

| Stage | Detail |
|-------|--------|
| **Input** | 3 original gzipped CSVs (1300 / 1300 / 1378 rows) |
| **Synthetic rows generated** | 5700 |
| **Output** | 3 CSVs expanded to 7000 / 7000 / 7078 rows |

## Rendering

View the Mermaid diagram in GitHub, Mermaid Live Editor, VS Code, or Obsidian.
