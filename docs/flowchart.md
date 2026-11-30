# Hotel Reservation Management System — Program Flowchart

```mermaid
flowchart TD
    Start(["Start Program (main.py)"]) --> InitCheck{"All 5 tables exist in hotel.db?"}

    InitCheck -- "No" --> RunScripts["Execute schema.sql and seed.sql"]
    InitCheck -- "Yes" --> ConnectDB["Connect to SQLite and enable PRAGMA foreign_keys = ON"]
    RunScripts --> ConnectDB

    ConnectDB --> InitErr{"Connection Error?"}
    InitErr -- "Yes" --> PrintCrit["Rollback and Print Critical Database Error"] --> CloseDB
    InitErr -- "No" --> Menu["Display Main Menu (Options 0 - 9)"]

    Menu --> ReadChoice["Read User Menu Choice"]
    ReadChoice --> Decision{"Evaluate Choice"}

    Decision -- "1, 2, 3 (SELECT)" --> SelectBasic["Execute SELECT / JOIN Query"]
    SelectBasic --> DisplayRows["Display Formatted Table Results"] --> Menu

    Decision -- "4, 5 (Search)" --> ReadSearch["Read User Search Input (Name or Dates)"]
    ReadSearch --> ValidSearch{"Valid Input?"}
    ValidSearch -- "No" --> InputWarn["Print Validation Warning"] --> Menu
    ValidSearch -- "Yes" --> ParamSelect["Execute Parameterized SELECT (?)"]
    ParamSelect --> DisplayRows

    Decision -- "6, 7, 8, 9 (INSERT / UPDATE / DELETE)" --> ReadMod["Read Modification Input from User"]
    ReadMod --> ValidMod{"Valid Input and Room Available?"}
    ValidMod -- "No" --> InputWarn
    ValidMod -- "Yes" --> ExecMod["Execute Parameterized INSERT / UPDATE / DELETE (?)"]

    ExecMod --> ModErr{"sqlite3.Error?"}
    ModErr -- "Yes" --> Rollback["conn.rollback() and Print Error Message"] --> Menu
    ModErr -- "No" --> Commit["conn.commit() and Print Success Message"] --> Menu

    Decision -- "Other" --> InvalidMsg["Print Invalid Choice Warning"] --> Menu

    Decision -- "0 (Exit)" --> CloseDB["finally: conn.close() (Release DB Resources)"]
    CloseDB --> End(["End Program"])
```
