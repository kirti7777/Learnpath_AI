/**
 * LearnPath AI - Main Application JavaScript
 * Vanilla JavaScript implementation for interactive controls, tooltips, and navigation
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Initialize Bootstrap Tooltips if available
  const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
  if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
    tooltipTriggerList.forEach(function (tooltipTriggerEl) {
      new bootstrap.Tooltip(tooltipTriggerEl);
    });
  }

  // 2. Active Sidebar and Navbar Link Highlighting based on current path
  const currentPath = window.location.pathname;
  const navLinks = document.querySelectorAll('.lp-nav-link, .lp-sidebar-link');

  navLinks.forEach(link => {
    const href = link.getAttribute('href');
    if (href && (href === currentPath || (currentPath.includes(href) && href !== '/' && href !== '#'))) {
      link.classList.add('active');
    }
  });

  // 3. Demo Quick Fill for Login Credentials
  const demoFillBtn = document.getElementById('btn-fill-demo');
  if (demoFillBtn) {
    demoFillBtn.addEventListener('click', function () {
      const emailInput = document.getElementById('loginEmail');
      const passInput = document.getElementById('loginPassword');
      if (emailInput && passInput) {
        emailInput.value = 'alex.morgan@university.edu';
        passInput.value = 'DemoPassword123!';
        
        // Visual feedback
        this.innerHTML = '<i class="bi bi-check2-circle text-success me-1"></i> Credentials Applied';
        setTimeout(() => {
          this.innerHTML = '<i class="bi bi-person-check me-1"></i> Fill Demo Student';
        }, 2000);
      }
    });
  }

  // 4. Career Selection Card Interaction
  const careerCards = document.querySelectorAll('.lp-career-card');
  careerCards.forEach(card => {
    const selectBtn = card.querySelector('.btn-select-career');
    if (selectBtn) {
      selectBtn.addEventListener('click', function (e) {
        e.preventDefault();
        
        // Remove active state from all cards
        careerCards.forEach(c => {
          c.classList.remove('border-success', 'shadow-sm');
          const btn = c.querySelector('.btn-select-career');
          if (btn) {
            btn.classList.remove('btn-sage-primary');
            btn.classList.add('btn-sage-outline');
            btn.innerHTML = '<i class="bi bi-bullseye me-1"></i> Set as Target Goal';
          }
        });

        // Set active state on clicked card
        card.classList.add('border-success', 'shadow-sm');
        selectBtn.classList.remove('btn-sage-outline');
        selectBtn.classList.add('btn-sage-primary');
        selectBtn.innerHTML = '<i class="bi bi-check-circle-fill me-1"></i> Active Career Goal';

        showToastNotification('Career Goal Updated', 'Your target path has been set to: ' + card.dataset.careerTitle);
      });
    }
  });

  // 5. Toast Notification Helper
  function showToastNotification(title, message) {
    let toastContainer = document.getElementById('lp-toast-container');
    if (!toastContainer) {
      toastContainer = document.createElement('div');
      toastContainer.id = 'lp-toast-container';
      toastContainer.className = 'toast-container position-fixed bottom-0 end-0 p-3';
      toastContainer.style.zIndex = '1090';
      document.body.appendChild(toastContainer);
    }

    const toastEl = document.createElement('div');
    toastEl.className = 'toast align-items-center border-0 shadow-lg';
    toastEl.setAttribute('role', 'alert');
    toastEl.setAttribute('aria-live', 'assertive');
    toastEl.setAttribute('aria-atomic', 'true');
    toastEl.style.backgroundColor = '#ffffff';
    toastEl.style.borderLeft = '4px solid var(--lp-sage-primary)';

    toastEl.innerHTML = `
      <div class="d-flex">
        <div class="toast-body">
          <div class="fw-bold text-dark mb-1 d-flex align-items-center gap-2">
            <i class="bi bi-info-circle-fill text-success"></i> ${title}
          </div>
          <div class="small text-muted">${message}</div>
        </div>
        <button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
      </div>
    `;

    toastContainer.appendChild(toastEl);
    if (typeof bootstrap !== 'undefined' && bootstrap.Toast) {
      const toast = new bootstrap.Toast(toastEl, { delay: 3500 });
      toast.show();
      toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
    }
  }

  // Expose toast helper globally
  window.lpToast = showToastNotification;
});
