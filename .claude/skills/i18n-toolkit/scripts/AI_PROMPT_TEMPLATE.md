
I have generated the `i18n_intermediate.json` file (attached/content below) which maps translation keys to their Figma context.

Please process this JSON and generate a final CSV with the following columns:
`key_(variant)`, `string_content`, `instruction`, `max_length`, `support_type`, `placeholder_name`.

**Detailed Requirements:**

1.  **Instruction Column Format**:
    Combine context, user journey, outcome, translation, and terms into a single narrative string:
    `"This string appears in [Component] as part of [User Journey] to [Outcome]. zh-CN Suggestion: [Simplified Chinese Translation] [Terms: Term1, Term2]"`

    *   *Component*: Infer from `parent_frame`, `visual_type` (e.g., Button, Header, Toast).
    *   *User Journey*: Infer from the context/key name (e.g., "during Checkout", "when deleting item").
    *   *Outcome*: What happens? (e.g., "to confirm deletion").
    *   *Terms*: Identify specific nouns/jargon (e.g., "Dev", "CA", "Handle") and list them in brackets at the end. Ensure that terms are translated consistently across all strings (e.g., if "Dev" is "开发者" once, it must be "开发者" everywhere).

2.  **Max Length**:
    *   Use the `suggested_max_length` from the JSON.
    *   If `0` or unlimited, leave the cell EMPTY (do not write "0").

3.  **Output**:
    *   Provide the result as a CSV code block or file download.

**Data:**
[Paste the content of i18n_intermediate.json here]
