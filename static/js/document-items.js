function initializeDocumentPhotoPreview(form) {
    const dialog = form.querySelector("#document-photo-preview");
    const image = dialog.querySelector("img");

    form.addEventListener("click", (event) => {
        const thumbnail = event.target.closest("[data-item-photo-url]");
        if (thumbnail) {
            image.src = thumbnail.dataset.itemPhotoUrl;
            dialog.showModal();
        }
    });
    dialog.querySelector("button").addEventListener("click", () => dialog.close());
    dialog.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            event.stopPropagation();
        }
    });
    dialog.addEventListener("close", () => image.removeAttribute("src"));
}

function initializeDocumentItems(form, bindRow) {
    initializeDocumentPhotoPreview(form);
    const table = form.querySelector("[data-document-items]");
    const architecture = form.elements.document_architecture;
    const totalForms = form.elements["items-TOTAL_FORMS"];
    const rowTemplate = form.querySelector("[data-document-item-template]");
    const sectionTemplate = form.querySelector("[data-document-section-template]");
    const plainBody = table.tBodies[0];

    const sectioned = () => architecture.value === "sectioned";
    const rows = (body) => Array.from(body.querySelectorAll("[data-document-item]"));
    const sectionField = (row) => row.querySelector('[name$="-section_name"]');
    const deleteField = (row) => row.querySelector('[name$="-DELETE"]');
    const sourceSelector = 'select[name$="-product"], input[name$="-description"]';

    function hasItem(row) {
        return row.querySelector('[name$="-id"]').value !== "" ||
            Array.from(row.querySelectorAll(sourceSelector)).some((input) => input.value.trim() !== "");
    }

    function addSection(name) {
        const body = table.createTBody();
        const heading = sectionTemplate.content.firstElementChild.cloneNode(true);
        const title = heading.querySelector("input");
        title.value = name;
        title.addEventListener("input", () => syncSection(body));
        body.append(heading);
        return body;
    }

    function syncSection(body) {
        const title = body.querySelector(".document-section-field input");
        for (const row of rows(body)) {
            sectionField(row).value = hasItem(row) ? title.value : "";
        }
    }

    function ensureBlankRow(body) {
        const last = rows(body).filter((row) => !row.hidden).at(-1);
        if (last && !hasItem(last)) {
            return;
        }

        const row = rowTemplate.content.firstElementChild.cloneNode(true);
        for (const element of row.querySelectorAll("[name], [id], [for]")) {
            for (const attr of ["name", "id", "for"]) {
                const value = element.getAttribute(attr);
                if (value?.includes("__prefix__")) {
                    element.setAttribute(attr, value.replace("__prefix__", totalForms.value));
                }
            }
        }
        if (sectioned()) {
            row.dataset.documentSectionPlaceholder = "";
        }
        totalForms.value = Number(totalForms.value) + 1;
        body.append(row);
        bindRow(row);
    }

    function updateMode() {
        if (!sectioned()) {
            return;
        }
        if (!plainBody.isConnected) {
            for (const body of table.tBodies) {
                syncSection(body);
                ensureBlankRow(body);
            }
            return;
        }

        const sections = new Map();
        const blankRows = [];
        for (const row of rows(plainBody)) {
            const name = sectionField(row).value.trim();
            if (!hasItem(row) && !name) {
                blankRows.push(row);
                continue;
            }
            if (!sections.has(name)) {
                sections.set(name, addSection(name));
            }
            sections.get(name).append(row);
        }
        const lastBody = table.tBodies.length > 1 ? table.tBodies[table.tBodies.length - 1] : addSection("");
        lastBody.append(...blankRows);
        plainBody.remove();
        for (const body of table.tBodies) {
            ensureBlankRow(body);
        }
    }

    function itemEdited(event) {
        const row = event.target.closest("[data-document-item]");
        if (!row) {
            return;
        }
        delete row.dataset.documentSectionPlaceholder;
        if (!event.target.matches(sourceSelector)) {
            return;
        }

        const body = row.parentElement;
        if (sectioned()) {
            const title = body.querySelector(".document-section-field input");
            sectionField(row).value = hasItem(row) ? title.value : "";
        }
        ensureBlankRow(sectioned() ? body : table.tBodies[table.tBodies.length - 1]);
    }

    for (const row of rows(plainBody)) {
        row.hidden = deleteField(row).checked;
        bindRow(row);
    }
    architecture.addEventListener("change", updateMode);
    form.addEventListener("input", itemEdited);
    form.addEventListener("change", itemEdited);
    form.addEventListener("click", (event) => {
        if (sectioned() && event.target.closest("[data-add-document-section]")) {
            const body = addSection("");
            ensureBlankRow(body);
            body.querySelector(".document-section-field input").focus();
        }

        const remove = event.target.closest("[data-delete-document-item]");
        if (remove) {
            const row = remove.closest("[data-document-item]");
            deleteField(row).checked = true;
            row.hidden = true;
            ensureBlankRow(sectioned() ? row.parentElement : table.tBodies[table.tBodies.length - 1]);
        }
    });
    updateMode();
}
