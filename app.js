const API_URL = 'http://localhost:5000/api';

// DOM Elements
const sourceSelect = document.getElementById('source');
const destSelect = document.getElementById('destination');
const searchForm = document.getElementById('search-form');
const resultsSection = document.getElementById('results-section');
const busesContainer = document.getElementById('buses-container');
const routeMeta = document.getElementById('route-meta');
const bookingModal = document.getElementById('booking-modal');

let currentFare = 0;

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    if(sourceSelect && destSelect) {
        loadLocations();
    }
});

// Load Locations for Selects
async function loadLocations() {
    try {
        const response = await fetch(`${API_URL}/locations`);
        const data = await response.json();
        
        data.sources.forEach(source => {
            const opt = document.createElement('option');
            opt.value = source;
            opt.textContent = source;
            sourceSelect.appendChild(opt);
        });

        data.destinations.forEach(dest => {
            const opt = document.createElement('option');
            opt.value = dest;
            opt.textContent = dest;
            destSelect.appendChild(opt);
        });
    } catch (error) {
        console.error("Failed to load locations", error);
    }
}

function swapLocations() {
    const temp = sourceSelect.value;
    sourceSelect.value = destSelect.value;
    destSelect.value = temp;
}

// Handle Search
if(searchForm) {
    searchForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const source = sourceSelect.value;
        const dest = destSelect.value;

        if(!source || !dest) return;

        try {
            resultsSection.style.display = 'block';
            busesContainer.innerHTML = '<p>Loading routes...</p>';
            
            const response = await fetch(`${API_URL}/search?source=${encodeURIComponent(source)}&destination=${encodeURIComponent(dest)}`);
            const buses = await response.json();
            
            displayResults(buses, source, dest);
        } catch (error) {
            busesContainer.innerHTML = '<p class="error-text">Failed to fetch routes. Ensure backend is running.</p>';
        }
    });
}

function displayResults(buses, source, dest) {
    if(buses.length === 0) {
        busesContainer.innerHTML = '<p>No buses found for this route.</p>';
        routeMeta.innerHTML = '';
        return;
    }

    // Set Meta
    const first = buses[0];
    routeMeta.innerHTML = `
        <span><i class="fa-solid fa-road"></i> ${first.distance}</span>
        <span><i class="fa-regular fa-clock"></i> ~${first.estimated_time}</span>
    `;

    busesContainer.innerHTML = '';
    buses.forEach(bus => {
        const statusClass = bus.status.toLowerCase().replace(' ', '');
        const card = document.createElement('div');
        card.className = 'bus-card';
        card.innerHTML = `
            <div class="bus-header">
                <span class="bus-number"><i class="fa-solid fa-bus-simple"></i> ${bus.bus_number}</span>
                <span class="badge ${statusClass}">${bus.status}</span>
            </div>
            
            <div class="bus-timeline">
                <div class="timeline-point">
                    <div class="time">${bus.departure_time}</div>
                    <div class="place">${source}</div>
                </div>
                
                <div class="timeline-line">
                    <i class="fa-solid fa-chevron-right"></i>
                </div>
                
                <div class="timeline-point">
                    <div class="time">${bus.arrival_time}</div>
                    <div class="place">${dest}</div>
                </div>
            </div>

            <div class="bus-footer">
                <div>
                    <div class="bus-price">$${bus.fare.toFixed(2)}</div>
                    <div class="seats-info">${bus.available_seats} seats available</div>
                </div>
                <button class="btn-primary" onclick="openBookingModal(${bus.id}, '${bus.bus_number}', ${bus.fare}, '${bus.departure_time}')" ${bus.available_seats === 0 ? 'disabled' : ''}>
                    ${bus.available_seats === 0 ? 'Full' : 'Book Now'}
                </button>
            </div>
        `;
        busesContainer.appendChild(card);
    });
}

// Booking Modal Logic
function openBookingModal(busId, busNumber, fare, time) {
    const user = JSON.parse(localStorage.getItem('aerobus_user'));
    if(!user) {
        alert("Please log in to book a ticket.");
        window.location.href = 'login.html';
        return;
    }

    currentFare = fare;
    document.getElementById('book-bus-id').value = busId;
    document.getElementById('booking-details').innerHTML = `
        <strong>Bus:</strong> ${busNumber} <br>
        <strong>Departure:</strong> ${time} <br>
        <strong>Fare per seat:</strong> $${fare.toFixed(2)}
    `;
    updateTotal();
    bookingModal.style.display = 'flex';
}

function closeModal() {
    bookingModal.style.display = 'none';
    document.getElementById('booking-form').reset();
    document.getElementById('booking-error').innerText = '';
}

function updateTotal() {
    const seats = document.getElementById('seat-count').value;
    const total = seats * currentFare;
    document.getElementById('total-price').innerText = total.toFixed(2);
}

const bookingForm = document.getElementById('booking-form');
if(bookingForm) {
    bookingForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const user = JSON.parse(localStorage.getItem('aerobus_user'));
        
        const payload = {
            user_id: user.id,
            bus_id: document.getElementById('book-bus-id').value,
            passenger_name: document.getElementById('passenger-name').value,
            seats: parseInt(document.getElementById('seat-count').value)
        };

        try {
            const res = await fetch(`${API_URL}/book`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            
            if(data.success) {
                alert("Booking Confirmed!");
                closeModal();
                // Refresh search to update seats
                searchForm.dispatchEvent(new Event('submit'));
            } else {
                document.getElementById('booking-error').innerText = data.message;
            }
        } catch (error) {
            document.getElementById('booking-error').innerText = "Network Error. Try again.";
        }
    });
}
