const bookingModal = document.getElementById('bookingmodal');
const bookingform = document.getElementById('bookingForm');

// Services loaded from main.py
async function loadServices() {
    try {
        const response = await fetch('http://127.0.0.1:8000/services');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const services = await response.json();
        const serviceContainer = document.getElementById('services_offered');
        if (!serviceContainer) {
            throw new Error('Service container not found in the DOM');
        }
        const template = serviceContainer.querySelector('.card');
        if(!template){
            throw new Error ("Card template not found")
        }

        serviceContainer.innerHTML = ''; // Clear previous options

        const cards =  services.map(service=>{
            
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
                //clear old messages
                document.getElementById("bookingMessage").textContent="";
                bookingModal.showModal()
            })

            return card;

           // serviceContainer.appendChild(card);
         
        });
        serviceContainer.innerHTML="";
        cards.forEach(card =>{
            serviceContainer.appendChild(card);
        })
    }
    catch (error) {
        console.error('Error loading services:', error);
        //document.getElementById('services_offered').textContent = 'Error loading services. Please try again.';
    }
}
//close pop up
document.getElementById('closeModal').addEventListener('click',()=>{
    bookingModal.close();
});
//submit button to the backend
bookingform.addEventListener('submit', async(event)=>{
    event.preventDefault();

    const bookingData= {
        service: document.getElementById('selectedSerice').value,
        price: document.getElementById('selecetedPrice').value,
        customer_name: document.getElementById('firstName').value,
        customer_lastname: document.getElementById('lastName').value,
        cellNo: document.getElementById('cellNo').value,
        appointment_date: document.getElementById('appointmendate').value,
        appointment_time: document.getElementById('appointment_time').value
    }
    try{
        const response = await fetch('https://127.0.0.1:8000/bookings',{
            method: 'POST',
            headers:{
                'Content-Type':'application/json'
            },
            body: JSON.stringify(bookingData)
        })
    }
    catch(error){
        console.error('Booking error: ', error);
        document.getElementById('bookingMessage').textContent= 'Could not submit booking. Please try again!'
    }

})

document.addEventListener('DOMContentLoaded',loadServices);