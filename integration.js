const API_BASE_URL = 'http://127.0.0.1:8000';

const bookingModal = document.getElementById('bookingmodal');
const bookingform = document.getElementById('bookingForm');
const bookingMessage = document.getElementById('bookingMessage');
const servicesMessage = document.getElementById('serviceMessage');


// Services loaded from main.py

async function loadServices() {
    const serviceContainer = document.getElementById('services_offered');

    if (!serviceContainer || !servicesMessage) {
        console.error('Services container or message element is missing.');
        return;
    }

    // Save the original card before clearing the container
    const template = serviceContainer.querySelector('.card');

    if (!template) {
        servicesMessage.textContent = 'The service card template could not be found.';
        return;
    }

    try {
        servicesMessage.textContent = 'Loading services...';

        const response = await fetch(`${API_BASE_URL}/services`);

        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }

        const services = await response.json();

        if (!Array.isArray(services) || services.length === 0) {
            serviceContainer.innerHTML = '';
            servicesMessage.textContent = 'There are currently no services available.';
            return;
        }

        // Preserve the template and clear the container once
        const cardTemplate = template.cloneNode(true);
        serviceContainer.innerHTML = '';

        services.forEach((service) => {
            const card = cardTemplate.cloneNode(true);

            card.querySelector('.service-name').textContent = service.name;
            card.querySelector('.description').textContent = service.description;
            card.querySelector('.service-price').textContent =
                `R${Number(service.price).toFixed(2)}`;

            const bookButton = card.querySelector('.card-btn');

            bookButton.addEventListener('click', () => {
                bookingform.reset();

                document.getElementById('selectedService').value = service.name;
                document.getElementById('selectedPrice').value =
                    `R${Number(service.price).toFixed(2)}`;

                bookingMessage.textContent = '';
                document.body.classList.add('modal-open');
                bookingModal.showModal();
            });

            serviceContainer.appendChild(card);
        });

        servicesMessage.textContent = '';

    } catch (error) {
        console.error('Error loading services:', error);

        servicesMessage.textContent =
            'Could not load services. Check that the Python server is running!';
    }
}



//submit button to the backend
bookingform.addEventListener('submit', async(event)=>{
    event.preventDefault();

    const bookingData= {
        service: document.getElementById('selectedService').value.trim(),
        price: document.getElementById('selectedPrice').value.trim(),
        customer_name: document.getElementById('firstName').value.trim(),
        customer_lastname: document.getElementById('lastName').value.trim(),
        cellNo: document.getElementById('cellNo').value.trim(),
        appointment_date: document.getElementById('appointment_date').value,
        appointment_time: document.getElementById('appointment_time').value
    };

    const submitButton = document.getElementById('submitBooking');
    submitButton.disabled =true;
    bookingMessage.textContent = 'Submitting your appointment...';


    try{
        const response = await fetch(`${API_BASE_URL}/bookings`,{
            method: 'POST',
            headers:{
                'Content-Type':'application/json'
            },
            body: JSON.stringify(bookingData)
        })

        const result = await response.json();
        if(!response.ok){
            throw new Error(result.error || 'The booking could not be submitted')
        }
        bookingMessage.textContent = result.message || 'Booking submitted successfully';
        bookingform.reset();

        //close the dialoig after showuing the successfull response
        window.setTimeout(()=> bookingModal.close(), 1200);
    }
    catch(error){
        console.error('Booking error: ', error);
        bookingMessage.textContent= error.message || 'Could not submit booking. Please try again!'
    }
    finally{
        submitButton.disabled = false;
    }

})
//close pop up
const closeModalButton = document.getElementById('closeModal');

if (closeModalButton && bookingModal){
    closeModalButton.addEventListener('click',()=>{
        bookingModal.close();
    })
}
// Unlock background whenever the dialog closes
bookingModal.addEventListener('close', () => {
    document.body.classList.remove('modal-open');})

    
document.addEventListener('DOMContentLoaded',loadServices);