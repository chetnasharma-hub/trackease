from django.shortcuts import render, get_object_or_404, redirect
from django.shortcuts import render, redirect
from .models import *
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
import random, string
from django.core.mail import send_mail
from django.conf import settings
from decimal import Decimal, InvalidOperation
from .services.openroute import get_distance_km



def check_price(request):
    states = State.objects.all()
    result = None

    if request.method == "POST":
        try:
            from_state = State.objects.get(id=request.POST.get("from_state"))
            to_state = State.objects.get(id=request.POST.get("to_state"))

            weight = Decimal(request.POST.get("weight"))
            delivery_type = request.POST.get("delivery_type")

            distance_km = get_distance_km(from_state, to_state)

            rule = PricingRule.objects.filter(delivery_type=delivery_type,is_active=True).first()

            if not rule:
                raise ValueError("Pricing rule not found")

            total_price = (rule.base_price +Decimal(distance_km) * rule.price_per_km + weight * rule.price_per_kg)

            result = {"distance": round(distance_km, 2), "price": round(total_price, 2), "delivery_type": delivery_type
            }

        except (InvalidOperation, ValueError) as e:
            messages.error(request, str(e))

    return render(request,"home.html", {"states": states, "result": result})



def courier_create(request):

    if 'user_id' not in request.session:
        messages.warning(request, "Please log in first")
        return redirect("logincreate")

    if request.method == "POST":

        sender_state_id = request.POST.get("sender_branch")
        recipient_state_id = request.POST.get("recipient_branch")

        if not sender_state_id or not recipient_state_id:
            messages.error(request, "Please select both states")
            return redirect("courier_create")

        sender_state = State.objects.get(id=sender_state_id)
        recipient_state = State.objects.get(id=recipient_state_id)

        sender = Sender.objects.create(
            sender_name=request.POST.get("sender_name"),
            sender_branch=sender_state,
            sender_address=request.POST.get("sender_address"),
            sender_contact=request.POST.get("sender_contact"),
            sender_pincode=request.POST.get("sender_pincode"),
        )

        recipient = Recipient.objects.create(
            recipient_name=request.POST.get("recipient_name"),
            recipient_branch=recipient_state,
            recipient_address=request.POST.get("recipient_address"),
            recipient_contact=request.POST.get("recipient_contact"),
            recipient_pincode=request.POST.get("recipient_pincode"),
        )

        try:
            distance_km = get_distance_km(sender_state, recipient_state)
        except Exception as e:
            messages.error(request, str(e))
            return redirect("courier_create")

      
        weight_str = request.POST.get("weight")
        if not weight_str:
            messages.error(request, "Please enter the weight")
            return redirect("courier_create")

        try:
            weight = Decimal(weight_str)
        except InvalidOperation:
            messages.error(request, "Invalid weight entered")
            return redirect("courier_create")
        
        delivery_type = request.POST.get("delivery_type")

        rule = PricingRule.objects.filter( delivery_type=delivery_type, is_active=True).first()

        total_price = (rule.base_price + Decimal(distance_km) * rule.price_per_km + weight * rule.price_per_kg)

        courier = Courier.objects.create(
            title=request.POST.get("title"),
            description=request.POST.get("description"),
            delivery_type=delivery_type,
            weight=weight,
            sender=sender,
            recipient=recipient,
            distance_km=distance_km,
            total_price = round(total_price, 2)  

        )

        messages.success(
            request,
            f"Courier created! Distance: {distance_km} km"
        )

        return redirect("courier_detail", pk=courier.pk)

    states = State.objects.all()
    profile = Info.objects.filter(id=request.session.get("user_id")).first()

    return render(
        request,
        "courier_create.html",
        {"states": states, "profile": profile}
    )



def courier_detail(request, pk):
    courier = get_object_or_404(Courier.objects.select_related('sender','recipient'), pk=pk)
    
    profile = None
    user_id = request.session.get("user_id")
    if user_id:
        try:
            profile = Info.objects.get(id=user_id)
        except Info.DoesNotExist:
            pass
    return render(request, 'courier_detail.html', {'courier': courier, "profile":profile})






# --------        Login Logout Register End       ---------


#  Register 

def register(request):

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        
        if password != confirm_password:
            messages.warning(request, "Passwords do not match!")
            return render(request, "register.html")
        
        
        
        
        if Info.objects.filter(username=username).exists():
            messages.warning(request, "Username already taken!")
            return render(request, "register.html")

        
        hashed_password = make_password(password)
        Info.objects.create(
            username=username,
            password=hashed_password,
            email=email
        )

        messages.success(request, "Registration successful! Please log in.")
        return redirect("login")

    return render(request, "register.html")

#  Login

def login(request):
    if request.method == "POST":
        username = request.POST.get("name")
        password = request.POST.get("pass")
        
        if not username or not password:
            messages.warning(request, "All fields are required.")
            return redirect("login")
        
        try:
            user = Info.objects.get(username=username)
            if check_password(password, user.password):
                request.session['user_id']=user.id
                messages.success(request, "LogIn Successful!")
                return redirect("home")
            else:
                messages.warning(request, "Incorrect password.")
                return redirect("login")

        except Info.DoesNotExist:
            messages.warning(request, "No user found.")
            return redirect("login")

    
    return render(request, "login.html")


#  LOGIN FOR CREATIG PARCEL

def logincreate(request):
    if request.method == "POST":
        username = request.POST.get("name")
        password = request.POST.get("pass")
        
        if not username or not password:
            messages.warning(request, "All fields are required.")
            return redirect("logincreate")
        
        try:
            user = Info.objects.get(username=username)
            if check_password(password, user.password):
                request.session['user_id']=user.id
                messages.success(request, "LogIn Successful!")
                return redirect("courier_create")
            else:
                messages.warning(request, "Incorrect password.")
                return redirect("logincreate")

        except Info.DoesNotExist:
            messages.warning(request, "No user found.")
            return redirect("logincreate")

    
    return render(request, "login.html")
  
#    Logout

def logout(request):
    request.session.flush()
    messages.warning(request, "Logged out Successfully!!")
    return redirect("home")


# --------        Login Logout Register End       ---------
\
def home(request):

    profile = None
    user_id = request.session.get("user_id")

    if user_id:
        try:
            profile = Info.objects.get(id=user_id)
        except Info.DoesNotExist:
            profile = None


    states = State.objects.all()
    result = None

    if request.method == "POST" and "check_price" in request.POST:
        try:
            from_state = State.objects.get(id=request.POST.get("from_state"))
            to_state = State.objects.get(id=request.POST.get("to_state"))

            weight = Decimal(request.POST.get("weight"))
            delivery_type = request.POST.get("delivery_type")

            distance_km = get_distance_km(from_state, to_state)

            rule = PricingRule.objects.filter(delivery_type=delivery_type,is_active=True).first()

            if not rule:
                raise ValueError("Pricing rule not found")

            total_price = (rule.base_price + Decimal(distance_km) * rule.price_per_km + weight * rule.price_per_kg)

            result = {"distance": round(distance_km, 2),"price": round(total_price, 2),"delivery_type": delivery_type,}

        except (InvalidOperation, ValueError) as e:
            messages.error(request, str(e))

    return render(request, "home.html", {"states": states,"result": result,"profile": profile,})
    


def intro(request):
    return render(request, 'intro.html', { 'is_logged_in': 'user_id' in request.session })


def profile(request):
    user_id = request.session.get("user_id")
    if not user_id:
        messages.warning(request, "Please log in first")
        return redirect("login")

    profile = get_object_or_404(Info, id=user_id)

    if request.method == "POST":
        profile.name = request.POST.get("name")
        profile.username = request.POST.get("username")
        profile.email = request.POST.get("email")
        profile.phone_number = request.POST.get("phone_number")

        if 'profile_pic' in request.FILES:
            profile.profile_pic = request.FILES['profile_pic']

        profile.save()
        messages.success(request, "Profile updated!")
        return redirect("profile")
    
    profile = None
    user_id = request.session.get("user_id")
    if user_id:
        try:
            profile = Info.objects.get(id=user_id)
        except Info.DoesNotExist:
            pass    

    return render(request, "profile.html", {"profile": profile})



def tracking(request):
    if 'user_id' not in request.session:
        messages.warning(request, "Please Log In first")
        return redirect("login") 
    
    if request.method == "POST":
        tracknumber = request.POST.get("trackno")
        
        if not tracknumber:
            messages.warning(request, "Please enter a tracking no.")
            return redirect("home")
        
        try:
            courier = Courier.objects.get(courier_ref_id=tracknumber)
            return redirect("tracking_result", ref_id=courier.courier_ref_id)

        except Courier.DoesNotExist:
            messages.warning(request, "Courier with this Tracking number doesnot exist🙁")
            return redirect("home")

    return redirect("home")


def tracking_result(request, ref_id):
    if 'user_id' not in request.session:
        messages.warning(request, "Please Log In first")
        return redirect("login") 
    
    courier = get_object_or_404(Courier, courier_ref_id=ref_id)
    profile = None
    user_id = request.session.get("user_id")
    if user_id:
        try:
            profile = Info.objects.get(id=user_id)
        except Info.DoesNotExist:
            pass    
    return render(request, "tracking_result.html", {"courier": courier, "profile":profile})

# Send Details

def send_details(request, ref_id):
    user_id = request.session.get("user_id")
    if not user_id:
        messages.warning(request, "Please log in first")
        return redirect("login")
    courier = get_object_or_404(Courier, courier_ref_id=ref_id)
    
    if request.method == "POST":
        email = request.POST.get("email")

        send_mail(
            subject="Your Courier Tracking Details",
            message=(
                f"Courier Tracking Details\n\n"
                f"Tracking No: {courier.courier_ref_id}\n"
                f"Title: {courier.title}\n"
                f"Status: {courier.status}\n"
                f"Current Location: {courier.current_location}\n"
                f"Track here: http://127.0.0.1:8000/tracking_result/{courier.courier_ref_id}/"
            ),
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[email],
            fail_silently=False,
        )

        messages.success(request, "Courier details sent to your email 📧")
        return redirect("courier_detail", pk=courier.pk)

    return redirect("courier_detail",  pk=courier.pk)


#  Reset Password 

def reset_password(request):
    if request.method == "POST":
        email = request.POST.get("email")
        try:
            user = Info.objects.get(email=email)
            charc = string.digits+string.ascii_letters
            new_password = ''
            for i in range(10):
                new_password += random.choice(charc)
            print(new_password)    
            user.password = make_password(new_password)
            user.save()
            
            send_mail(
                subject='Your New Password',
                message=f'Your new passowrd is: {new_password}',
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[email],
                fail_silently=False,   
            )
            messages.success(request, 'A new password has been sent to your email')
            return redirect('login')
        except Info.DoesNotExist:
            messages.warning(request, "User with this email doesnot exist.")
            
            return redirect("login")

    return redirect('login')   

