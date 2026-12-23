
/**
 * LearnPath AI - Roadmap Management
 * Handles topic status updates, SQLite persistence and filters.
 */

document.addEventListener('DOMContentLoaded', function () {

    const roadmapContainer = document.getElementById('lp-roadmap-flow');

    if (!roadmapContainer) return;


    // --------------------------------------------------
    // 1. UPDATE TOPIC STATUS THROUGH FLASK API
    // --------------------------------------------------

    async function updateTopicStatus(topicId, status) {

        try {

            const response = await fetch('/api/roadmap/update-status', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                credentials: 'same-origin',
                body: JSON.stringify({
                    topic_id: topicId,
                    status: status
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.error || 'Unable to update topic status.');
            }

            updateTopicUI(topicId, data.status);
            updateProgressUI(data);

            if (window.lpToast) {
                window.lpToast(
                    'Roadmap Updated',
                    'Topic status saved successfully.'
                );
            }

            return true;

        } catch (error) {

            console.error('Roadmap update failed:', error);

            alert(error.message || 'Could not save your progress.');

            return false;
        }
    }


    // --------------------------------------------------
    // 2. UPDATE TOPIC APPEARANCE
    // --------------------------------------------------

    function updateTopicUI(topicId, status) {

        const topicCard = document.getElementById('topic-card-' + topicId);

        if (!topicCard) return;

        const checkbox = topicCard.querySelector('.lp-milestone-checkbox');
        const title = topicCard.querySelector('.task-title');

        const statusButton = document.querySelector(
            '.status-btn-label-' + topicId
        );

        // Update topic status
        topicCard.dataset.status = status;

        // Update checkbox
        if (checkbox) {
            checkbox.checked = status === 'completed';
        }

        // Update topic title
        if (title) {

            title.classList.remove(
                'text-decoration-line-through',
                'text-muted',
                'text-dark'
            );

            if (status === 'completed') {
                title.classList.add(
                    'text-decoration-line-through',
                    'text-muted'
                );
            } else {
                title.classList.add('text-dark');
            }
        }

        // Update card background
        topicCard.classList.remove(
            'bg-light',
            'bg-white',
            'border-success-subtle',
            'border-primary-subtle',
            'shadow-sm'
        );

        if (status === 'completed') {

            topicCard.classList.add(
                'bg-light',
                'border-success-subtle'
            );

        } else if (status === 'in_progress') {

            topicCard.classList.add(
                'bg-white',
                'border-primary-subtle',
                'shadow-sm'
            );

        } else {

            topicCard.classList.add('bg-white');
        }

        // Update dropdown button
        if (statusButton) {

            statusButton.classList.remove(
                'btn-success',
                'btn-primary',
                'btn-outline-secondary'
            );

            if (status === 'completed') {

                statusButton.classList.add('btn-success');

                statusButton.innerHTML =
                    '<i class="bi bi-check-circle me-1"></i>Completed';

            } else if (status === 'in_progress') {

                statusButton.classList.add('btn-primary');

                statusButton.innerHTML =
                    '<i class="bi bi-play-circle me-1"></i>In Progress';

            } else {

                statusButton.classList.add('btn-outline-secondary');

                statusButton.innerHTML =
                    '<i class="bi bi-circle me-1"></i>Not Started';
            }
        }

        // Refresh filters after changing status
        applyFilters();
    }


    // --------------------------------------------------
    // 3. DROPDOWN STATUS OPTIONS
    // --------------------------------------------------

    roadmapContainer.addEventListener('click', async function (event) {

        const statusLink = event.target.closest('.status-action-link');

        if (!statusLink) return;

        event.preventDefault();

        const topicId = statusLink.dataset.topicId;
        const newStatus = statusLink.dataset.status;

        const allowedStatuses = [
            'not_started',
            'in_progress',
            'completed'
        ];

        if (!topicId || !allowedStatuses.includes(newStatus)) {
            return;
        }

        const topicCard = document.getElementById('topic-card-' + topicId);

        if (!topicCard) return;

        const oldStatus = topicCard.dataset.status;

        if (oldStatus === newStatus) return;

        // Update the screen immediately
        updateTopicUI(topicId, newStatus);

        // Save to SQLite through Flask
        const saved = await updateTopicStatus(topicId, newStatus);

        // Restore old status if saving fails
        if (!saved) {
            updateTopicUI(topicId, oldStatus);
        }
    });


    // --------------------------------------------------
    // 4. CHECKBOX STATUS
    // --------------------------------------------------

    roadmapContainer.addEventListener('change', async function (event) {

        const checkbox = event.target.closest('.lp-milestone-checkbox');

        if (!checkbox) return;

        const topicId = checkbox.dataset.topicId;

        if (!topicId) return;

        const topicCard = document.getElementById('topic-card-' + topicId);

        if (!topicCard) return;

        const oldStatus = topicCard.dataset.status;

        const newStatus = checkbox.checked
            ? 'completed'
            : 'not_started';

        if (oldStatus === newStatus) return;

        updateTopicUI(topicId, newStatus);

        const saved = await updateTopicStatus(topicId, newStatus);

        if (!saved) {
            updateTopicUI(topicId, oldStatus);
        }
    });


    // --------------------------------------------------
    // 5. UPDATE OVERALL PROGRESS
    // --------------------------------------------------

    function updateProgressUI(data) {

        const progressBar = document.getElementById('roadmap-overall-bar');

        if (progressBar) {
            progressBar.style.width = data.overall_progress + '%';
        }

        // Update progress labels where available
        const percentLabel = document.getElementById('roadmap-overall-percent');

        if (percentLabel) {
            percentLabel.textContent = data.overall_progress + '%';
        }

        const completedLabel = document.getElementById('roadmap-completed-count');

        if (completedLabel) {
            completedLabel.textContent =
                data.completed_milestones + ' of ' +
                data.total_milestones + ' Completed';
        }

        // Update the summary cards
        const summaryCards = document.querySelectorAll('.lp-card');

        if (summaryCards.length >= 4) {

            const values = [
                data.overall_progress + '%',
                data.in_progress_milestones,
                data.not_started_milestones
            ];

            summaryCards.forEach(function (card) {

                const heading = card.querySelector('h3');
                const label = card.querySelector('span');

                if (!heading || !label) return;

                const headingLabel = label.textContent.trim();

                if (headingLabel === 'Overall Progress') {
                    heading.textContent = values[0];
                }

                if (headingLabel === 'In Progress') {
                    heading.textContent = values[1];
                }

                if (headingLabel === 'Not Started') {
                    heading.textContent = values[2];
                }
            });
        }
    }


    // --------------------------------------------------
    // 6. STATUS AND PRIORITY FILTERS
    // --------------------------------------------------

    const filterButtons = document.querySelectorAll('.btn-status-filter');
    const priorityFilter = document.getElementById('priorityFilterSelect');

    let selectedStatus = 'all';
    let selectedPriority = 'all';


    function applyFilters() {

        const topicCards = roadmapContainer.querySelectorAll('.topic-card-item');

        topicCards.forEach(function (card) {

            const topicStatus = card.dataset.status;
            const topicPriority = (card.dataset.priority || '')
                .toLowerCase()
                .replace(' priority', '')
                .trim();

            const statusMatches =
                selectedStatus === 'all' ||
                topicStatus === selectedStatus;

            const priorityMatches =
                selectedPriority === 'all' ||
                topicPriority === selectedPriority.toLowerCase();

            card.style.display =
                statusMatches && priorityMatches ? '' : 'none';
        });

        // Hide phases without visible topics
        const phases = roadmapContainer.querySelectorAll('.phase-card-block');

        phases.forEach(function (phase) {

            const visibleTopics = Array.from(
                phase.querySelectorAll('.topic-card-item')
            ).some(function (card) {
                return card.style.display !== 'none';
            });

            phase.style.display = visibleTopics ? '' : 'none';
        });
    }


    filterButtons.forEach(function (button) {

        button.addEventListener('click', function () {

            selectedStatus = this.dataset.filter || 'all';

            filterButtons.forEach(function (btn) {

                btn.classList.remove('active', 'btn-sage-primary');
                btn.classList.add('btn-sage-outline');

            });

            this.classList.remove('btn-sage-outline');
            this.classList.add('active', 'btn-sage-primary');

            applyFilters();
        });
    });


    if (priorityFilter) {

        priorityFilter.addEventListener('change', function () {

            selectedPriority = this.value || 'all';

            applyFilters();
        });
    }


    // --------------------------------------------------
    // 7. INITIALIZE PROGRESS BARS
    // --------------------------------------------------

    document.querySelectorAll('.js-progress-bar').forEach(function (bar) {

        let progress = parseFloat(bar.dataset.progress) || 0;

        progress = Math.max(0, Math.min(100, progress));

        bar.style.width = progress + '%';
    });


    // Initial filter setup
    applyFilters();

});
