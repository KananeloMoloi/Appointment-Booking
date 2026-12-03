const API_BASE_URL = window.location.origin;

const bookingModal = document.getElementById('bookingmodal');
const bookingform = document.getElementById('bookingForm');
const bookingMessage = document.getElementById('bookingMessage');
const servicesMessage = document.getElementById('servicesMessage');


// Services loaded from main.py
async function loadServices() {

    const serviceContainer = document.getElementById('services_offered');
    const template = serviceContainer.querySelector('.card');

    if(!template){
            servicesMessage.textContent ='The service card template could not be found.';
            return;
        }

    try {
        const response = await fetch(`${API_BASE_URL}/services`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const services = await response.json();
       
        if (!Array.isArray(services)|| services===0) {
            servicesMessage.textContent ='There are currently no services available';
            return;
        }
        
       
        serviceContainer.innerHTML = ''; // Clear previous options

        servicesMessage.textContent ='';

        services.forEach((service)=>{
            
            const card = template.cloneNode(true);

            //insert service deatils
            card.querySelector('.service-name').textContent = service.name;
            card.querySelector('.description').textContent = service.description;
            card.querySelector('.service-price').textContent = `R${Number(service.price).toFixed(2)}`;
            //card.querySelector('.service-image').src = service.image_url || 'default-image.jpg';
            
            //Book now button
            const bookButton = card.querySelector('.card-btn');

            bookButton.addEventListener("click",()=>{
                document.getElementById('selectedService').value = service.name;
                document.getElementById('selectedPrice').value =`R${Number(service.price).toFixed(2)}`;

                bookingform.reset();


                document.getElementById('selectedService').value= service.name;
                document.getElementById('selectedPrice').value =`R${Number(service.price).toFixed(2)}`;

                //clear old messages
                bookingMessage.textContent='';
                bookingModal.showModal()
            });

           serviceContainer.appendChild(card);
         
        });
        serviceContainer.innerHTML="";
        cards.forEach(card =>{
            serviceContainer.appendChild(card);
        })
    }
    catch (error) {
        console.error('Error loading services:', error);
        servicesMessage.textContent = 'Could not load services. Check that the python server is running!';
        //document.getElementById('services_offered').textContent = 'Error loading services. Please try again.';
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
        appointment_date: document.getElementById('appointmen_date').value,
        appointment_time: document.getElementById('appointment_time').value
    };

    const submitButton = document.getElementById('submitButton');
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
        window.setTimeout(()=> bookingModal.closest(), 1200);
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
document.getElementById('closeModal').addEventListener('click',()=>{
    bookingModal.close();
});
document.addEventListener('DOMContentLoaded',loadServices);