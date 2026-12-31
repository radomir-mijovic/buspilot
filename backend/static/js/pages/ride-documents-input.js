// Lists the files chosen in the ride form's documents input, each with an X to remove it.
(function () {
  const input = document.getElementById("id_documents");
  const list = document.getElementById("documents-list");
  if (!input || !list) return;

  function render() {
    list.replaceChildren();
    Array.from(input.files).forEach((file, index) => {
      const li = document.createElement("li");

      const name = document.createElement("span");
      name.textContent = `${file.name} (${(file.size / 1024).toFixed(0)} KB)`;

      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "documents-list__remove";
      remove.setAttribute("aria-label", `Ukloni ${file.name}`);
      remove.textContent = "×";
      remove.addEventListener("click", () => removeFile(index));

      li.append(name, remove);
      list.appendChild(li);
    });
    list.hidden = input.files.length === 0;
  }

  // A FileList is read-only, so rebuild it without the removed file.
  function removeFile(index) {
    const transfer = new DataTransfer();
    Array.from(input.files).forEach((file, i) => {
      if (i !== index) transfer.items.add(file);
    });
    input.files = transfer.files;
    render();
  }

  input.addEventListener("change", render);
})();
