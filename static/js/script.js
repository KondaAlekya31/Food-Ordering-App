
let registerform=document.getElementById('registerform');
if(registerform){
    registerform.addEventListener('submit',function(event){
    let firstname=document.getElementById('firstname').value;
     let lastname=document.getElementById('lastname').value;
    let email=document.getElementById('email').value;
    let password=document.getElementById('password').value;
     let mobileno=document.getElementById('mobileno').value;
      let location=document.getElementById('location').value;
       let zipcode=document.getElementById('zipcode').value;
    if(firstname==='' || lastname=== '' || email==='' || password==='' || mobileno==='' || location==='' || zipcode===''){
        alert('please fill the details');
    }
    else{
        alert('Registration form is submitted successfully');
    }
});
}


let searchFood = document.getElementById('searchFood');
let availabilityFilter = document.getElementById('availabilityFilter');
function filterFoods() {
    let searchValue = searchFood.value.toLowerCase();
    let filterValue = availabilityFilter.value;
    let foodCards = document.getElementsByClassName('food-item');
    let visibleCount = 0;
    for (let i = 0; i < foodCards.length; i++) {
        let foodName = foodCards[i].getElementsByClassName('food-name')[0].innerText.toLowerCase();
        let isAvailable = foodCards[i].getAttribute('data-available');
        let matchesSearch = foodName.includes(searchValue);
        let matchesAvailability = (filterValue === 'all' || isAvailable === 'true');
        if (matchesSearch && matchesAvailability) {
            foodCards[i].style.display = 'block';
            visibleCount++;
        }
        else {
            foodCards[i].style.display = 'none';
        }
    }
    let noFoodMessage = document.getElementById('noFoodMessage');
    if (visibleCount === 0) {
        noFoodMessage.style.display = 'block';
    }
    else {
        noFoodMessage.style.display = 'none';
    }
}
if (searchFood && availabilityFilter) {
    searchFood.addEventListener('input', filterFoods);
    availabilityFilter.addEventListener('change', filterFoods);
}
let cart=[];
function addToCart(foodName){
    let existingItem=cart.find(function(item){
        return item.name===foodName;
    });
    if (existingItem){
        existingItem.quantity++;
    }
    else{
         let foodCard = [...document.getElementsByClassName('food-item')].find(function(card){
        return card.querySelector('.food-name').innerText === foodName;
    });
    let foodPrice = Number(foodCard.querySelector('.food-price').innerText.replace('₹',''));
    cart.push({name:foodName, quantity:1, price:foodPrice});
    }
    let cartList=document.getElementById('cartList');
    cartList.innerHTML='';
    for(let i=0;i<cart.length;i++){
        let li=document.createElement('li');
        li.innerHTML=cart[i].name + ' - Quantity:' +cart[i].quantity;
        let removeBtn=document.createElement('button');
        removeBtn.className='remove-cart-btn';
        removeBtn.innerHTML='Remove';
        li.appendChild(removeBtn);
        removeBtn.addEventListener('click',function(){
            if(cart[i].quantity >1){
                cart[i].quantity--;
                li.innerHTML=cart[i].name + ' - Quantity:' + cart[i].quantity;
                li.appendChild(removeBtn);
            }
            else{
                cart.splice(i,1);
                li.remove();
            }
            let totalItems=0;
            for(let i=0;i<cart.length;i++){
                totalItems +=cart[i].quantity;
            }
            document.getElementById('cartCount').innerHTML="Cart Items: " + totalItems;
            let updatedTotalPrice = 0;

for(let i=0;i<cart.length;i++){
    updatedTotalPrice += cart[i].quantity * cart[i].price;
}

document.getElementById('totalPrice').innerHTML = "Total Price: ₹" + updatedTotalPrice;
        });
    cartList.appendChild(li);
    }
    let totalPrice=0;
    for(let i=0;i<cart.length;i++){
        totalPrice+=cart[i].quantity*cart[i].price;
    }
    document.getElementById('totalPrice').innerHTML="Total Price :₹" + totalPrice;
    let totalItems = 0;
for(let i=0;i<cart.length;i++){
    totalItems += cart[i].quantity;
}
document.getElementById('cartCount').innerHTML = "Cart Items: " + totalItems; 
    alert(foodName + ' added to cart Successfully!');
    console.log(cart);
    console.log("Total items in cart:", totalItems)
}
let checkoutBtn = document.getElementById('checkoutBtn');

if (checkoutBtn) {
    checkoutBtn.addEventListener('click', function() {

        if (cart.length === 0) {
            alert('Your cart is empty! Please add Food Items.');
        }
        else {
            localStorage.setItem('cart', JSON.stringify(cart));
            window.location.href = '/checkout';
        }

    });
}

let checkoutItems = document.getElementById('checkoutItems');

if (checkoutItems) {

    let savedCart = JSON.parse(localStorage.getItem('cart') || '[]');
    let total = 0;

    if (savedCart.length === 0) {
        checkoutItems.innerHTML = '<p>Your cart is empty!</p>';
    }
    else {
        for (let i = 0; i < savedCart.length; i++) {

            let item = savedCart[i];

            let p = document.createElement('p');

            p.innerHTML = item.name +
                ' - Quantity: ' + item.quantity +
                ' - Price: ₹' + item.price;

            checkoutItems.appendChild(p);

            total += item.quantity * item.price;
        }
    }

    document.getElementById('checkoutTotal').innerHTML ='Total Price: ₹' + total;
}
let placeOrderBtn = document.getElementById('placeOrderBtn');
if (placeOrderBtn) {
    placeOrderBtn.addEventListener('click', function() {
        let cart = JSON.parse(localStorage.getItem('cart'));
        fetch('/place_order', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(cart)
        })
        .then(response => response.json())
        .then(data => {
            if(data.success){
            alert(data.message);
            localStorage.removeItem('cart');
            window.location.href='/menu';
            }
        });
    });
}
function togglePassword(id) {
    let passwordInput = document.getElementById(id);
    if (passwordInput.type === "password") {
        passwordInput.type = "text";
    } else {
        passwordInput.type = "password";
    }
}