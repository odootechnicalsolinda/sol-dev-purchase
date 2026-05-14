# Dia Logistics Indonesia (DLI) - Odoo Customizations

This repository contains custom Odoo modules developed for **Dia Logistics Indonesia (DLI)**. These modules are designed to streamline operations and enhance the functionality of the standard Odoo ERP system.

## 📦 Custom Modules

The following Odoo modules have been customized or developed for DLI:

- **Sales (`dli_sale`)**: Enhancements for merging quotations and automated management of expired quotations.
- **Purchase (`dli_purchase`)**: Custom workflows and reporting for procurement processes.
- **Fleet (`dli_fleet`)**: Specialized management for vehicle operations and logistics.
- **Inventory (`dli_stock`)**: Advanced stock management and warehouse operation improvements.
- **Approval (`dli_approval`)**: Custom approval workflows for various business documents.
- **Expense (`dli_hr_expense`)**: Streamlined employee expense reporting and reimbursement.
- **Accounting (`dli_account`)**: Financial reporting and localization adjustments for Indonesian standards.
- **Employee (`dli_hr`)**: Human resources management and employee record enhancements.

---

## 🛠 Git Guidelines

To maintain a clean and professional code history, please follow these guidelines when contributing to this repository.

### Commit Message Structure

Commit messages should consist of four parts: **tag**, **module**, **short description**, and **full description**.

**Format:**

```text
[TAG] module: describe your change in a short sentence (ideally < 50 chars)

Long version of the change description, including the rationale for the change,
or a summary of the feature being introduced.

Please spend a lot more time describing WHY the change is being done rather
than WHAT is being changed. This is usually easy to grasp by actually reading
the diff. WHAT should be explained only if there are technical choices
or decision involved. In that case explain WHY this decision was taken.

End the message with references:
task-123 (related to task)
Fixes #123 (close related issue on Github)
Closes #123 (close related PR on Github)
opw-123 (related to ticket)
```

### Tag and Module Name

Tags are used to prefix your commit. Use one of the following:

- **`[FIX]`**: for bug fixes: mostly used in stable version but also valid if you are fixing a recent bug in development version;
- **`[REF]`**: for refactoring: when a feature is heavily rewritten;
- **`[ADD]`**: for adding new modules;
- **`[REM]`**: for removing resources: removing dead code, removing views, removing modules, …;
- **`[REV]`**: for reverting commits: if a commit causes issues or is not wanted reverting it is done using this tag;
- **`[MOV]`**: for moving files: use git move and do not change content of moved file otherwise Git may lose track and history of the file; also used when moving code from one file to another;
- **`[REL]`**: for release commits: new major or minor stable versions;
- **`[IMP]`**: for improvements: most of the changes done in development version are incremental improvements not related to another tag;
- **`[MERGE]`**: for merge commits: used in forward port of bug fixes but also as main commit for feature involving several separated commits;
- **`[CLA]`**: for signing the Odoo Individual Contributor License;
- **`[I18N]`**: for changes in translation files;
- **`[PERF]`**: for performance patches;
- **`[CLN]`**: for code cleanup;
- **`[LINT]`**: for linting passes;

**Module Name**: Use the technical name of the modified module (e.g., `dli_sale`). If several modules are modified, list them or use `various`.

### Commit Message Header

After tag and module name comes a meaningful commit message header. It should be self-explanatory and include the reason behind the change. Do not use single words like “bugfix” or “improvements”. Try to limit the header length to about 50 characters for readability.

- **Rule of Thumb**: The header should make a valid sentence once concatenated with _"if applied, this commit will..."_.
- _Example_: `[IMP] base: prevent to archive users linked to active partners` is correct as it makes a valid sentence: _"if applied, this commit will prevent to archive users..."_

### Commit Message Full Description

In the message description, specify the part of the code impacted by your changes and a description of the changes.

1.  **Explain WHY**: First explain WHY you are modifying code. What is important if someone goes back to your commit in decades is the purpose of the change.
2.  **Technical Choices**: What you did can be found in the commit itself. If there were technical choices involved, explain them here.
3.  **Split Commits**: Avoid commits which simultaneously impact multiple modules. Try to split into different commits where impacted modules are different.
4.  **Be Descriptive**: Don’t hesitate to be a bit verbose. Most people will only see your commit message and judge your work based on those few sentences.

---

## 🚀 Getting Started

1. Clone the repository.
2. Add the module paths to your Odoo `addons-path` configuration.
3. Update the app list in Odoo and install the desired **DLI** modules.
