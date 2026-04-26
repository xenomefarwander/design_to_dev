```mermaid
graph TD
    %% Phase 1: Implementation
    subgraph Phase_1 [Phase 1: Source Authoring]
        A(Start) --> B{New String Type}
        B -->|Standard| C[Standard ID and Text]
        B -->|Plural| D["ID: base_plural_id<br>Text: Includes '{numerus}'"]
        C --> E[Save to Master JSON]
        D --> E
    end

    %% Phase 2: Generation
    subgraph Phase_2 [Phase 2: L10n Engineering]
        E --> F[[Run generate_plurals.py]]
        F --> G{"Text has '{numerus}'?"}
        
        G -->|Yes| H{Determine Locale}
        G -->|No| I[Copy as-is to all files]

        H -->|EN/DE/FR| J["Generate 2 IDs:<br>_one, _other"]
        H -->|PL| K["Generate 3 IDs:<br>_one, _few, _many"]
    end

    %% Phase 3: Translation
    subgraph Phase_3 [Phase 3: Localization]
        J --> L[en_US.json / de_DE.json]
        K --> M[pl_PL.json]
        
        L --> N["Translators apply rules for<br>singular vs. plural"]
        M --> O["Translators apply rules for<br>1 vs. 2-4 vs. 5+"]
    end

%% Phase 4: Integration
    subgraph Phase_4 [Phase 4: Integration into Production]
        N --> P[Translated JSONs]
        O --> P
        P --> Q[["Run ./sync/source.py"]]
        Q --> R[["Run ./sync/translations.py"]]
        
        R --> S{Match ID in .ts file}
        S -->|Yes| T["Update source to %n<br>Populate numerusform tags"]
        T --> U["Final Validated .ts Production Files"]
    end

    U --> V(End: Ready for Build)

    %% Styling
    style F fill:#f96,stroke:#333,stroke-width:2px
    style Q fill:#81c784,stroke:#333,stroke-width:2px
    style R fill:#81c784,stroke:#333,stroke-width:2px
```