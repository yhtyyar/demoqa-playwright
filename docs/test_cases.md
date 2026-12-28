# DemoQA test cases

Manual descriptions of the six core flows. The automated tests are not numbered: each one is named after
the behaviour it checks (see `tests/`), and the pytest markers (`smoke`, `regression`) carry the priority. Accessibility checks (`a11y` marker) have no manual
case: the expected result of each page is its entry in `tests/a11y_baseline.json`.

## TC-001: TextBox — submit the form with valid data

| Field            | Value                                                 |
|------------------|-------------------------------------------------------|
| **ID**           | TC-001                                                |
| **Priority**     | P0 (Smoke)                                                |
| **Type**         | Functional                                            |
| **Precondition** | The user is on `/text-box` |

### Steps

1. Open `https://demoqa.com/text-box`
2. Enter "John Doe" in "Full Name"
3. Enter "john@example.com" in "Email"
4. Enter "123 Main St" in "Current Address"
5. Enter "456 Oak Ave" in "Permanent Address"
6. Click "Submit"

### Expected result

- A confirmation block appears
- All the entered data is shown
- The text in the block matches the entered values

---

## TC-002: CheckBox — select and verify checkboxes

| Field            | Value                                                 |
|------------------|-------------------------------------------------------|
| **ID**           | TC-002                                                |
| **Priority**     | P1 (Regression)                                                |
| **Type**         | Functional                                            |
| **Precondition** | The user is on `/checkbox` |

### Steps

1. Open `/checkbox`
2. Expand "Home", then "Desktop", with the arrow next to each node (the page has no "Expand All" button)
3. Check "Notes"

### Expected result

- The "Notes" checkbox is checked
- The result block shows "notes"

---

## TC-003: RadioButton — select "Impressive"

| Field            | Value                                                 |
|------------------|-------------------------------------------------------|
| **ID**           | TC-003                                                |
| **Priority**     | P0 (Smoke)                                                |
| **Type**         | Functional                                            |
| **Precondition** | The user is on `/radio-button` |

### Steps

1. Open `/radio-button`
2. Select the "Impressive" option

### Expected result

- The radio button is selected
- The text "Impressive" appears

---

## TC-004: WebTables — add a record to the table

| Field            | Value                                                 |
|------------------|-------------------------------------------------------|
| **ID**           | TC-004                                                |
| **Priority**     | P1 (Regression)                                                |
| **Type**         | Functional                                            |
| **Precondition** | The user is on `/webtables` |

### Steps

1. Open `/webtables`
2. Click "Add"
3. Fill in the form: First Name, Last Name, Email, Age, Salary, Department
4. Click "Submit"

### Expected result

- The new record is shown in the table
- The data matches what was entered
- The number of rows increased by 1

---

## TC-005: Buttons — check every kind of click

| Field            | Value                                                 |
|------------------|-------------------------------------------------------|
| **ID**           | TC-005                                                |
| **Priority**     | P0 (Smoke)                                                |
| **Type**         | Functional                                            |
| **Precondition** | The user is on `/buttons` |

### Steps

1. Open `/buttons`
2. Click "Click Me" → check the message
3. Double-click "Double Click Me" → check the message
4. Right-click "Right Click Me" → check the message

### Expected result

- **Click Me:** "You have done a dynamic click"
- **Double Click Me:** "You have done a double click"
- **Right Click Me:** "You have done a right click"

---

## TC-006: Practice Form — fill in the form

| Field            | Value                                                 |
|------------------|-------------------------------------------------------|
| **ID**           | TC-006                                                |
| **Priority**     | P1 (Regression)                                                |
| **Type**         | Functional                                            |
| **Precondition** | The user is on `/automation-practice-form` |

### Steps

1. Open the Practice Form page
2. Fill in First Name, Last Name, Email, Mobile
3. Select a gender
4. Enter an address
5. Click Submit

### Expected result

- A modal window with the results appears
- The data matches what was entered
