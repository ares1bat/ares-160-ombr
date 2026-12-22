// Meta Pixel Lead: заявка або клік по основних CTA WhatsApp / Telegram / e-mail.
(function () {
  function trackLead() {
    if (typeof fbq === 'function') {
      fbq('track', 'Lead');
    }
  }

  function isLeadHref(href) {
    var value = String(href || '').trim().toLowerCase();
    if (!value) return false;
    if (value.indexOf('https://wa.me/') === 0 || value.indexOf('http://wa.me/') === 0) return true;
    if (value.indexOf('https://t.me/') === 0 || value.indexOf('http://t.me/') === 0) return true;
    if (value.indexOf('mailto:') === 0) return true;
    if (value.indexOf('legion.army.gov.ua') !== -1 && value.indexOf('#join') !== -1) return true;
    return false;
  }

  var form = document.getElementById('szch-form');
  if (form) {
    form.addEventListener('submit', function () {
      if (!form.checkValidity()) return;
      trackLead();
    });
  }

  document.addEventListener('click', function (event) {
    var node = event.target;
    if (!node || !node.closest) return;
    var link = node.closest('a');
    if (!link) return;
    if (isLeadHref(link.getAttribute('href'))) trackLead();
  });
})();
