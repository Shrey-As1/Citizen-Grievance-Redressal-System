document.addEventListener("DOMContentLoaded", function() {
    // Auto-dismiss alerts after 5 seconds
    setTimeout(function() {
        let alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            let bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Initialize data tables if available
    if (document.getElementById('dataTable')) {
        // Typically we'd initialize DataTables.js here if included
        // Example: new DataTable('#dataTable');
    }
});
