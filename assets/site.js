// Discord community count, shown only once the server is big enough to say something
(function () {
  var els = document.querySelectorAll('[data-discord-live]'); if (!els.length) return;
  fetch('https://discord.com/api/v10/invites/Tfgf46ymF5?with_counts=true')
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) {
      if (!d || !(d.approximate_member_count >= 50)) return;
      var f = new Intl.NumberFormat('fr-FR');
      els.forEach(function (el) {
        el.textContent = f.format(d.approximate_member_count) + ' membres · ' + f.format(d.approximate_presence_count) + ' en ligne';
        el.hidden = false;
      });
    })
    .catch(function () {});
})();
