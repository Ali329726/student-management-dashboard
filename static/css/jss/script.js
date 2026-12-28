document.addEventListener("DOMContentLoaded", function () {
  // Student search functionality
  const searchInput = document.getElementById("studentSearch");
  const studentsTable = document.getElementById("studentsTable");

  if (searchInput && studentsTable) {
    searchInput.addEventListener("input", function () {
      const searchValue = searchInput.value.toLowerCase();
      const rows = studentsTable.querySelectorAll("tbody tr");

      rows.forEach(function (row) {
        if (row.id === "emptyRow") return;

        const rowText = row.textContent.toLowerCase();

        row.style.display = rowText.includes(searchValue) ? "" : "none";
      });
    });
  }

  // Delete confirmation
  const deleteForms = document.querySelectorAll(".delete-form");

  deleteForms.forEach(function (form) {
    form.addEventListener("submit", function (event) {
      const confirmed = confirm(
        "Are you sure you want to delete this student?",
      );

      if (!confirmed) {
        event.preventDefault();
      }
    });
  });

  // Automatically hide notification messages
  const alerts = document.querySelectorAll(".alert");

  alerts.forEach(function (alert) {
    setTimeout(function () {
      alert.style.opacity = "0";

      setTimeout(function () {
        alert.remove();
      }, 400);
    }, 4000);
  });
});
