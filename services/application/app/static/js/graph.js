const ctx = document.getElementById('myChart');
const ctx_2 = document.getElementById('myChart2');
const ctx_3 = document.getElementById('myChart3');
const facility_data_text = document.getElementById('facility-data').textContent;
const activity_data_text = document.getElementById('activity-data').textContent;
const facility_usage = facility_data_text.slice(1, -1).split(', ').map(value=>Number(value));
const activity_usage = activity_data_text.slice(1, -1).split(', ').map(value=>Number(value));

new Chart(ctx, {
    type: 'bar',
    data: {
        labels: ['swimming', 'fitness', 'sc1', 'sc2', 'hall', 'climbing', 'studio'],
        datasets: [{
            label: 'Facility Usage (This Week)',
            data: facility_usage,
            borderWidth: 1,
        }],
    },
    options: {
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
});

new Chart(ctx_2, {
    type: 'doughnut',
    data: {
        labels: ['swimming', 'fitness', 'sc1', 'sc2', 'hall', 'climbing', 'studio'],
        datasets: [{
            label: 'Facility Usage (This Week)',
            data: facility_usage,
            backgroundColor: [
            'rgb(255, 99, 132)',
            'rgb(255, 159, 64)',
            'rgb(255, 205, 86)',
            'rgb(75, 192, 192)',
            'rgb(54, 162, 235)',
            'rgb(153, 102, 255)',
            'rgb(201, 203, 207)'
            ],
            hoverOffset: 4
        }]
    },
    options: {
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
})

new Chart(ctx_3, {
    type: 'bar',
    data: {
        labels: ['Pilates', 'Aerobics', 'Yoga', 'Swimming Team', 'Sports Hall'],
        datasets: [{
            label: 'Activities (This Week)',
            data: activity_usage,
            borderWidth: 1,
        }],
    },
    options: {
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
})
