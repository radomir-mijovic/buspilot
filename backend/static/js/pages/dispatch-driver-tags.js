document.addEventListener("DOMContentLoaded", function () {
  const driversField = document.querySelector('select[name="drivers"]');
  const sheet = document.querySelector('textarea[name="dispatch_sheet"]');
  const picker = document.getElementById("dispatch-driver-select");
  const insertBtn = document.getElementById("dispatch-insert-driver");
  if (!driversField || !sheet || !picker || !insertBtn) return;

  function refreshPicker() {
    picker.length = 1;
    Array.from(driversField.selectedOptions).forEach(function (opt) {
      picker.add(new Option(opt.text, opt.value));
    });
  }

  driversField.addEventListener("change", refreshPicker);
  refreshPicker();

  insertBtn.addEventListener("click", function () {
    const driverId = picker.value;
    if (!driverId) return;

    const name = picker.selectedOptions[0].text;
    const open = `[vozac:${driverId}] ${name}\n`;
    const close = `\n[/vozac]\n`;

    const start = sheet.selectionStart;
    const end = sheet.selectionEnd;
    const selected = sheet.value.slice(start, end);

    sheet.setRangeText(open + selected + close, start, end, "end");

    if (!selected) {
      const cursor = start + open.length;
      sheet.setSelectionRange(cursor, cursor);
    }
    sheet.focus();
  });
});
