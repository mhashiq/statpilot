# Decision Engine Architecture

StatPilot uses a deterministic, rule-based decision engine to select the appropriate statistical test.

## Decision Flowchart

```mermaid
graph TD
    Start[Input Data] --> Groups{Number of Groups?}
    Groups -->|2 Groups| Paired{Paired Data?}
    Groups -->|> 2 Groups| MultiNorm{Normality & Variance Homogeneous?}
    
    Paired -->|Yes| PairedNorm{All Groups Normal?}
    PairedNorm -->|Yes| PairedT[Paired t-test]
    PairedNorm -->|No| Wilcoxon[Wilcoxon signed-rank]
    
    Paired -->|No| UnpairedNorm{All Groups Normal?}
    UnpairedNorm -->|No| MannWhitney[Mann-Whitney U]
    UnpairedNorm -->|Yes| VarEqual{Variance Homogeneous?}
    VarEqual -->|Yes| IndT[Independent t-test]
    VarEqual -->|No| WelchT[Welch's t-test]
    
    MultiNorm -->|Yes| ANOVA[One-way ANOVA]
    MultiNorm -->|No| Kruskal[Kruskal-Wallis]
```
