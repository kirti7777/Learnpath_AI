/**
 * LearnPath AI - Skill Assessment Module
 * Handles multi-step diagnostic questions, visual selection, and roadmap generation
 */

document.addEventListener('DOMContentLoaded', function () {
  const assessmentContainer = document.getElementById('lp-assessment-flow');
  if (!assessmentContainer) return;

  let currentStep = 1;
  const totalSteps = 4;

  const stepElements = document.querySelectorAll('.assessment-step');
  const progressPercentEl = document.getElementById('assessment-progress-val');
  const progressBarEl = document.getElementById('assessment-progress-bar');
  const prevBtn = document.getElementById('btn-assessment-prev');
  const nextBtn = document.getElementById('btn-assessment-next');
  const submitBtn = document.getElementById('btn-assessment-submit');
  const stepCounterEl = document.getElementById('assessment-step-counter');

  const stepTitles = {
    1: 'Section 1 of 4: Core Programming & Algorithms',
    2: 'Section 2 of 4: Mathematics & Data Manipulation',
    3: 'Section 3 of 4: Machine Learning Foundations',
    4: 'Section 4 of 4: MLOps & Production Architecture'
  };

  // Option selection handler
  document.querySelectorAll('.lp-quiz-option').forEach(option => {
    option.addEventListener('click', function () {
      const parentStep = this.closest('.assessment-step');
      const questionId = this.dataset.question;

      // Clear sibling options for this question
      parentStep.querySelectorAll(`.lp-quiz-option[data-question="${questionId}"]`).forEach(opt => {
        opt.classList.remove('selected');
        const radio = opt.querySelector('input[type="radio"]');
        if (radio) radio.checked = false;
      });

      // Mark this option
      this.classList.add('selected');
      const currentRadio = this.querySelector('input[type="radio"]');
      if (currentRadio) currentRadio.checked = true;
    });
  });

  // Navigation handlers
  if (nextBtn) {
    nextBtn.addEventListener('click', function () {
      if (currentStep < totalSteps) {
        currentStep++;
        renderStep(currentStep);
      }
    });
  }

  if (prevBtn) {
    prevBtn.addEventListener('click', function () {
      if (currentStep > 1) {
        currentStep--;
        renderStep(currentStep);
      }
    });
  }

  function renderStep(step) {
    stepElements.forEach(el => {
      el.classList.add('d-none');
      if (parseInt(el.dataset.step) === step) {
        el.classList.remove('d-none');
      }
    });

    // Update progress bar
    const progress = Math.round((step / totalSteps) * 100);
    if (progressPercentEl) progressPercentEl.textContent = `${progress}%`;
    if (progressBarEl) progressBarEl.style.width = `${progress}%`;
    if (stepCounterEl) stepCounterEl.textContent = stepTitles[step] || `Section ${step} of ${totalSteps}`;

    // Update buttons
    if (prevBtn) {
      prevBtn.disabled = step === 1;
    }

    if (step === totalSteps) {
      if (nextBtn) nextBtn.classList.add('d-none');
      if (submitBtn) submitBtn.classList.remove('d-none');
    } else {
      if (nextBtn) nextBtn.classList.remove('d-none');
      if (submitBtn) submitBtn.classList.add('d-none');
    }

    // Scroll to top of assessment card
    assessmentContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
});
