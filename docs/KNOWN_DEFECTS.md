# Known defects of demoqa.com

Found while writing this suite and re-checked by hand on 2026-12-29 in Google Chrome (desktop, 1920×1080 unless stated).
demoqa is a practice site, so some of these may be intentional; the site does not say which.

**Watched by** names the test that describes the correct behaviour. Each is a strict `xfail`: the day the site is fixed
the test goes red, which is the signal to remove the marker and the row. "—" means the defect is only recorded here.

## Functional

| ID | Severity | Steps → actual result | Expected | Watched by |
| --- | --- | --- | --- | --- |
| D1 | Major | Web Tables: delete Cierra, then Alden → Cierra is back in the table | Only the chosen record is deleted | `test_known_defects.py::test_deleted_records_stay_deleted` |
| D2 | Major | Practice Form: submit valid data, press **Close** in the result window → it stays open, only Esc closes it | The window closes | `test_known_defects.py::test_result_window_closes` |
| D3 | Major | Profile with two books: **Delete All Books** → OK. The API answers 204 and the collection is empty, but the rows and the dialog stay until a reload | The table empties | `test_known_defects.py::test_delete_all_books_empties_the_table` |
| D4 | Major | Profile: **Delete Account** → OK. The account is gone (its token gets 401), but the page still shows the profile and the session cookies are kept | The user is logged out | `test_known_defects.py::test_deleting_the_account_logs_the_user_out` |
| D5 | Major | `/register`: fill in the form, press **Register** → "Please verify reCaptcha to register!", but there is no reCAPTCHA on the page and no request is sent. Seen in headless Chrome only | A user can register | — |
| D7 | Medium | Practice Form: state NCR, city Delhi, then change the state to Haryana → the city stays Delhi | The city is reset | `test_known_defects.py::test_changing_the_state_resets_the_city` |
| D9 | Medium | Web Tables: delete Alden, add a record → the new record and Kierra have the same id (`edit-record-3` twice) | Ids are unique | — |
| D11 | Medium | Open an unknown address, for example `/no-such-page` → a blank page and a `TypeError` in the console | A "not found" page | `test_known_defects.py::test_unknown_address_shows_a_page` |
| D12 | Medium | Broken Links: the "valid" image `/images/Toolsqa.jpg` is answered with HTML (200, `text/html`) | An image | `test_elements_extended.py::…::test_valid_image_is_served_as_an_image` |
| D13 | Medium | Book Store: `GET /BookStore/v1/Books` fails with 500 (mocked) → the whole page goes blank | An error message, the page stays usable | `test_network.py::…::test_server_error_keeps_the_page_usable` |
| D14 | Minor | `/books?search=9999999999999` → a book card with empty fields | "Book not found" | — |

## Security

| ID | Severity | Actual result | Expected | Watched by |
| --- | --- | --- | --- | --- |
| D6 | Major | `POST /Account/v1/Login` returns the password of the user in plain text | No password in any response | `api/test_bookstore_api.py::test_login_response_has_no_password` |

This is why the suite masks the password and the token of its temporary users in every report
(see `utils/redact.py`). Do not register on demoqa with a password you use elsewhere.

## Validation and layout

| ID | Severity | Actual result |
| --- | --- | --- |
| D8 | Minor | Practice Form accepts a name made of spaces, the phone `0000000000`, a birth date in 2099 and a PDF as the picture |
| D10 | Minor | Web Tables accepts a name made of spaces, the age 0 and an email that is already in the table |
| D15 | Minor | At 375 px `/webtables` is 642 px wide, so the whole page scrolls sideways |
| D16 | Trivial | Typos: "staus" (Links), "Permananet" (Text Box result), "Voilet" (Select Menu) |

Accessibility violations are kept separately, in [`tests/a11y_baseline.json`](../tests/a11y_baseline.json).
