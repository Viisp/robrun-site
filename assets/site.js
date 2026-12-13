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

// Discord invitation: a small card that shows once, after a few seconds of reading, never over the first look
(function () {
  var KEY = 'robrun-dc-pop', WEEK = 7 * 864e5;
  try { if (Date.now() - Number(localStorage.getItem(KEY) || 0) < WEEK) return; } catch (e) {}
  var shown = false, card;
  function remember() { try { localStorage.setItem(KEY, String(Date.now())); } catch (e) {} }
  function close() { if (!card) return; card.classList.remove('is-on'); remember(); setTimeout(function () { card.remove(); }, 250); document.removeEventListener('keydown', onKey); }
  function onKey(e) { if (e.key === 'Escape') close(); }
  function show() {
    if (shown) return; shown = true;
    card = document.createElement('aside');
    card.className = 'dc-pop'; card.setAttribute('role', 'dialog'); card.setAttribute('aria-labelledby', 'dc-pop-t');
    card.innerHTML =
      '<button class="dc-pop__x" type="button" aria-label="Fermer"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>' +
      '<p class="dc-pop__t" id="dc-pop-t">Tu joues seul&nbsp;?</p>' +
      '<p class="dc-pop__p">Sur le Discord, poste ton numéro de serveur et trouve un groupe de 3 en quelques minutes.</p>' +
      '<a class="btn btn--primary" href="https://discord.gg/Tfgf46ymF5">Rejoindre le Discord</a>';
    document.body.appendChild(card);
    card.querySelector('.dc-pop__x').addEventListener('click', close);
    card.querySelector('.btn').addEventListener('click', remember);
    document.addEventListener('keydown', onKey);
    requestAnimationFrame(function () { requestAnimationFrame(function () { card.classList.add('is-on'); }); });
  }
  var timer = setTimeout(show, 12000);
  window.addEventListener('scroll', function onScroll() {
    if (window.scrollY > window.innerHeight * 1.5) { clearTimeout(timer); window.removeEventListener('scroll', onScroll); setTimeout(show, 800); }
  }, { passive: true });
})();
