from django.http import HttpResponse
import requests
from requests.auth import HTTPBasicAuth
import json
from . credentials import MpesaAccessToken, LipanaMpesaPpassword

from django.shortcuts import render, redirect
from django.contrib import messages



def home(request):
    return render(request, 'home.html', {'navbar':'home'})


def token(request):
    try:
        consumer_key = 'Ux6hYKqrzlln4B6izOTxo0KuAy0tQCSKFoF2DGwrp5QlShXF'
        consumer_secret = 'SZGmFQ8hrGxalQAJiGM5dWROrA2QrQLu3tf6OIEuFbkOwVuwWiTSsKvshsCTsZDb'
        api_URL = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'

        r = requests.get(api_URL, auth=HTTPBasicAuth(
            consumer_key, consumer_secret), timeout=5)
        r.raise_for_status()  # Raise exception for bad status codes
        
        mpesa_access_token = json.loads(r.text)
        validated_mpesa_access_token = mpesa_access_token.get("access_token", "Token not found")

        return render(request, 'token.html', {"token": validated_mpesa_access_token})
    except requests.exceptions.RequestException as e:
        return render(request, 'token.html', {"token": f"Error: Unable to fetch token - {str(e)}"})
    except (json.JSONDecodeError, KeyError) as e:
        return render(request, 'token.html', {"token": f"Error: Invalid response format - {str(e)}"})



def pay(request):
    if request.method == "POST":
        phone = request.POST['phone']
        amount = request.POST['amount']
        access_token = MpesaAccessToken.validated_mpesa_access_token
        api_url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
        headers = {"Authorization": "Bearer %s" % access_token}
        payload = {
            "BusinessShortCode": LipanaMpesaPpassword.Business_short_code,
            "Password": LipanaMpesaPpassword.decode_password,
            "Timestamp": LipanaMpesaPpassword.lipa_time,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": amount,
            "PartyA": phone,
            "PartyB": LipanaMpesaPpassword.Business_short_code,
            "PhoneNumber": phone,
            "CallBackURL": "https://sandbox.safaricom.co.ke/mpesa/",
            "AccountReference": "Erick were",
            "TransactionDesc": "Web Development Charges"
        }

        response = requests.post(api_url, json=payload, headers=headers)
        return HttpResponse("success")
    
    return render(request, 'pay.html', {'navbar':'stk'})


def stk(request):
    return render(request, 'pay.html', {'navbar':'stk'})