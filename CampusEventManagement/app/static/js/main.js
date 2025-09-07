/**
 * Main JavaScript file for Campus Event Management Platform
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Flash message auto-dismiss
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert-dismissible.auto-dismiss');
        alerts.forEach(function(alert) {
            bootstrap.Alert.getOrCreateInstance(alert).close();
        });
    }, 5000);

    // Event search form handling
    const eventSearchForm = document.getElementById('event-search-form');
    if (eventSearchForm) {
        eventSearchForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const formData = new FormData(eventSearchForm);
            const searchParams = new URLSearchParams();
            
            for (const pair of formData.entries()) {
                if (pair[1]) {
                    searchParams.append(pair[0], pair[1]);
                }
            }
            
            window.location.href = '/events?' + searchParams.toString();
        });
    }

    // Event registration handling
    const registerButtons = document.querySelectorAll('.register-event-btn');
    registerButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const eventId = this.getAttribute('data-event-id');
            
            fetch(`/api/events/${eventId}/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRF-TOKEN': document.querySelector('meta[name="csrf-token"]').getAttribute('content')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Show success message
                    showAlert('success', 'Successfully registered for the event!');
                    // Update UI to show unregister button
                    this.classList.remove('btn-primary');
                    this.classList.add('btn-danger');
                    this.textContent = 'Cancel Registration';
                    this.classList.remove('register-event-btn');
                    this.classList.add('unregister-event-btn');
                } else {
                    showAlert('danger', data.message || 'Failed to register for the event');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred while processing your request');
            });
        });
    });

    // Event unregistration handling
    const unregisterButtons = document.querySelectorAll('.unregister-event-btn');
    unregisterButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const eventId = this.getAttribute('data-event-id');
            
            fetch(`/api/events/${eventId}/unregister`, {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRF-TOKEN': document.querySelector('meta[name="csrf-token"]').getAttribute('content')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Show success message
                    showAlert('success', 'Successfully unregistered from the event!');
                    // Update UI to show register button
                    this.classList.remove('btn-danger');
                    this.classList.add('btn-primary');
                    this.textContent = 'Register';
                    this.classList.remove('unregister-event-btn');
                    this.classList.add('register-event-btn');
                } else {
                    showAlert('danger', data.message || 'Failed to unregister from the event');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred while processing your request');
            });
        });
    });

    // Mark attendance handling
    const attendanceForm = document.getElementById('attendance-form');
    if (attendanceForm) {
        attendanceForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const eventId = this.getAttribute('data-event-id');
            const attendanceCode = document.getElementById('attendance-code').value;
            
            fetch(`/api/events/${eventId}/attendance`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRF-TOKEN': document.querySelector('meta[name="csrf-token"]').getAttribute('content')
                },
                body: JSON.stringify({ code: attendanceCode })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showAlert('success', 'Attendance marked successfully!');
                    // Update UI to show feedback form if available
                    const attendanceSection = document.getElementById('attendance-section');
                    const feedbackSection = document.getElementById('feedback-section');
                    if (attendanceSection && feedbackSection) {
                        attendanceSection.classList.add('d-none');
                        feedbackSection.classList.remove('d-none');
                    }
                } else {
                    showAlert('danger', data.message || 'Failed to mark attendance');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred while processing your request');
            });
        });
    }

    // Feedback form handling
    const feedbackForm = document.getElementById('feedback-form');
    if (feedbackForm) {
        feedbackForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const eventId = this.getAttribute('data-event-id');
            const rating = document.querySelector('input[name="rating"]:checked').value;
            const comments = document.getElementById('feedback-comments').value;
            
            fetch(`/api/events/${eventId}/feedback`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRF-TOKEN': document.querySelector('meta[name="csrf-token"]').getAttribute('content')
                },
                body: JSON.stringify({ rating, comments })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showAlert('success', 'Feedback submitted successfully!');
                    // Disable form after submission
                    feedbackForm.classList.add('disabled');
                    const inputs = feedbackForm.querySelectorAll('input, textarea');
                    inputs.forEach(input => input.setAttribute('disabled', 'disabled'));
                    feedbackForm.querySelector('button[type="submit"]').setAttribute('disabled', 'disabled');
                } else {
                    showAlert('danger', data.message || 'Failed to submit feedback');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred while processing your request');
            });
        });
    }

    // Admin event form handling
    const adminEventForm = document.getElementById('admin-event-form');
    if (adminEventForm) {
        adminEventForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const formData = new FormData(adminEventForm);
            const eventId = adminEventForm.getAttribute('data-event-id');
            const method = eventId ? 'PUT' : 'POST';
            const url = eventId ? `/api/events/${eventId}` : '/api/events';
            
            fetch(url, {
                method: method,
                headers: {
                    'X-CSRF-TOKEN': document.querySelector('meta[name="csrf-token"]').getAttribute('content')
                },
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showAlert('success', eventId ? 'Event updated successfully!' : 'Event created successfully!');
                    // Redirect to event list or detail page
                    setTimeout(() => {
                        window.location.href = eventId ? `/admin/events/${eventId}` : '/admin/events';
                    }, 1500);
                } else {
                    showAlert('danger', data.message || 'Failed to save event');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showAlert('danger', 'An error occurred while processing your request');
            });
        });
    }

    // Admin delete event handling
    const deleteEventButtons = document.querySelectorAll('.delete-event-btn');
    deleteEventButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            if (confirm('Are you sure you want to delete this event? This action cannot be undone.')) {
                const eventId = this.getAttribute('data-event-id');
                
                fetch(`/api/events/${eventId}`, {
                    method: 'DELETE',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRF-TOKEN': document.querySelector('meta[name="csrf-token"]').getAttribute('content')
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        showAlert('success', 'Event deleted successfully!');
                        // Remove event from list or redirect
                        const eventElement = document.getElementById(`event-${eventId}`);
                        if (eventElement) {
                            eventElement.remove();
                        } else {
                            setTimeout(() => {
                                window.location.href = '/admin/events';
                            }, 1500);
                        }
                    } else {
                        showAlert('danger', data.message || 'Failed to delete event');
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    showAlert('danger', 'An error occurred while processing your request');
                });
            }
        });
    });

    // Initialize date pickers
    const datePickers = document.querySelectorAll('.datepicker');
    if (datePickers.length > 0) {
        datePickers.forEach(picker => {
            // Using native date input, but could be replaced with a library
            picker.type = 'date';
        });
    }

    // Initialize time pickers
    const timePickers = document.querySelectorAll('.timepicker');
    if (timePickers.length > 0) {
        timePickers.forEach(picker => {
            // Using native time input, but could be replaced with a library
            picker.type = 'time';
        });
    }

    // Helper function to show alerts
    function showAlert(type, message) {
        const alertContainer = document.getElementById('alert-container');
        if (!alertContainer) return;
        
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show auto-dismiss`;
        alert.role = 'alert';
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        
        alertContainer.appendChild(alert);
        
        // Auto dismiss after 5 seconds
        setTimeout(() => {
            bootstrap.Alert.getOrCreateInstance(alert).close();
        }, 5000);
    }

    // Initialize charts if they exist
    initializeCharts();
});

// Function to initialize charts on admin dashboard
function initializeCharts() {
    // Event Type Distribution Chart
    const eventTypeChart = document.getElementById('eventTypeChart');
    if (eventTypeChart) {
        const ctx = eventTypeChart.getContext('2d');
        const data = JSON.parse(eventTypeChart.getAttribute('data-chart'));
        
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.labels,
                datasets: [{
                    data: data.values,
                    backgroundColor: [
                        '#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b',
                        '#5a5c69', '#858796', '#6f42c1', '#20c9a6', '#fd7e14'
                    ],
                    hoverBackgroundColor: [
                        '#2e59d9', '#17a673', '#2c9faf', '#dda20a', '#be2617',
                        '#484a54', '#6e707e', '#5a35a4', '#169b80', '#c96209'
                    ],
                    hoverBorderColor: "rgba(234, 236, 244, 1)",
                }]
            },
            options: {
                maintainAspectRatio: false,
                tooltips: {
                    backgroundColor: "rgb(255,255,255)",
                    bodyFontColor: "#858796",
                    borderColor: '#dddfeb',
                    borderWidth: 1,
                    xPadding: 15,
                    yPadding: 15,
                    displayColors: false,
                    caretPadding: 10,
                },
                legend: {
                    display: true,
                    position: 'bottom'
                },
                cutoutPercentage: 70,
            },
        });
    }

    // Monthly Events Chart
    const monthlyEventsChart = document.getElementById('monthlyEventsChart');
    if (monthlyEventsChart) {
        const ctx = monthlyEventsChart.getContext('2d');
        const data = JSON.parse(monthlyEventsChart.getAttribute('data-chart'));
        
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels,
                datasets: [{
                    label: "Events",
                    lineTension: 0.3,
                    backgroundColor: "rgba(78, 115, 223, 0.05)",
                    borderColor: "rgba(78, 115, 223, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointBorderColor: "rgba(78, 115, 223, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointHoverBorderColor: "rgba(78, 115, 223, 1)",
                    pointHitRadius: 10,
                    pointBorderWidth: 2,
                    data: data.values,
                }]
            },
            options: {
                maintainAspectRatio: false,
                layout: {
                    padding: {
                        left: 10,
                        right: 25,
                        top: 25,
                        bottom: 0
                    }
                },
                scales: {
                    xAxes: [{
                        time: {
                            unit: 'month'
                        },
                        gridLines: {
                            display: false,
                            drawBorder: false
                        },
                        ticks: {
                            maxTicksLimit: 7
                        }
                    }],
                    yAxes: [{
                        ticks: {
                            maxTicksLimit: 5,
                            padding: 10,
                            beginAtZero: true
                        },
                        gridLines: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2]
                        }
                    }],
                },
                legend: {
                    display: false
                },
                tooltips: {
                    backgroundColor: "rgb(255,255,255)",
                    bodyFontColor: "#858796",
                    titleMarginBottom: 10,
                    titleFontColor: '#6e707e',
                    titleFontSize: 14,
                    borderColor: '#dddfeb',
                    borderWidth: 1,
                    xPadding: 15,
                    yPadding: 15,
                    displayColors: false,
                    intersect: false,
                    mode: 'index',
                    caretPadding: 10,
                }
            }
        });
    }
}