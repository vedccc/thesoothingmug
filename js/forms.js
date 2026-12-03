(() => {
  'use strict';

  /* Enquiry and contact forms. Until an address to send them to exists, the form
     checks the fields and says plainly that nothing was sent. */

  const FORM_ENDPOINT = '';   // an address from your form or email service

  document.querySelectorAll('form.form').forEach((form) => {
    const status = form.querySelector('.form-status');
    const say = (message, kind = 'info') => {
      status.textContent = message;
      status.dataset.kind = kind;
    };

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const missing = [...form.querySelectorAll('[required]')].find((field) => !field.value.trim() || !field.validity.valid);
      if (missing) {
        say(missing.type === 'email' && missing.value ? 'That email address looks incomplete.' : 'Fill in your name, email and message so we can reply.', 'error');
        missing.focus();
        return;
      }
      if (!FORM_ENDPOINT) {
        say('The form is not connected yet, so your message has not been sent. Please come back soon.');
        return;
      }
      try {
        const response = await fetch(FORM_ENDPOINT, { method: 'POST', body: new FormData(form) });
        if (!response.ok) throw new Error(String(response.status));
        form.reset();
        say('Sent. We will reply within two working days.');
      } catch {
        say('We could not send that just now. Check your connection and try again.', 'error');
      }
    });
  });
})();
