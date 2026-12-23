# iOS check

A pass in the iOS Simulator, for what a phone-sized desktop browser can't show. It adds to the 375 screenshots, it doesn't replace them.

## When

Run it when the change touches text fields, focus, page height, fixed or sticky bars, or the shared button, select, date and field styles. Skip it for copy, colour, or a layout made of plain boxes.

No simulator, or no access to it: say "not checked on iOS" in the hand-off; that alone doesn't block it. A narrow desktop window, or Playwright's WebKit, doesn't count: neither has the on-screen keyboard, Safari's toolbar, zoom on focus or iOS's own controls.

## What to check

| Do | It should |
|---|---|
| Tap a field | Not zoom the page (text under 16px does), and stay visible above the keyboard |
| Open each field's keyboard | Fit the value: a decimal point for money, `@` for email, digits for a phone number |
| Close the keyboard with ✓, with Return, and by tapping outside | Bring fixed bars back, and keep what was typed |
| Type in one field, tap straight into another, then reload | Keep both |
| Open a panel or form | Not open a menu by itself: focusing a `<select>` opens it |
| Look at date, time and select controls | Stay inside the card: iOS gives them its own size and ignores `min-height` and padding until `appearance: none` |
| Look at every button, secondary ones too | Show its own colours: iOS draws an unstyled submit button blue with white text |
| Tap the last control on the page | Not be under Safari's toolbar |
| Read the copy | Make sense without a keyboard or mouse: no "click", Enter or Esc |

Do it upright. Add landscape or an iPad only where the layout changes there.

## Not a bug

Repeat a failure step by step, with a screenshot between steps, before you file it.

- Typed text cut short or saved half-done: a tap landed before the typing finished. Read the field before you press Save.
- A tap that did nothing, or hit the wrong thing: the page was still scrolling, or the keyboard was still opening.
- A word missing after typing a whole phrase at once: autocorrect. Type it in parts.
- A form that closes by itself: the dev server reloaded because a file changed. Don't edit code during the check.

## Report

List what you checked, what you didn't, and one screenshot per problem. Check a fix again in the simulator, not only in tests.
