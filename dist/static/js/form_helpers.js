document.addEventListener('DOMContentLoaded', function () {
    var today = new Date().toISOString().split('T')[0];
    document.querySelectorAll('input[type="date"]').forEach(function (el) {
        if (!el.min) el.min = today;
    });

    document.querySelectorAll('.diet-none-toggle input[type="checkbox"]').forEach(function (noneBox) {
        var group = noneBox.closest('.checkbox-group');
        if (!group) return;
        var others = Array.from(group.querySelectorAll('input[type="checkbox"]')).filter(function (cb) {
            return cb !== noneBox;
        });

        noneBox.addEventListener('change', function () {
            if (noneBox.checked) {
                others.forEach(function (cb) { cb.checked = false; });
            }
        });
        others.forEach(function (cb) {
            cb.addEventListener('change', function () {
                if (cb.checked) noneBox.checked = false;
            });
        });
    });
});
