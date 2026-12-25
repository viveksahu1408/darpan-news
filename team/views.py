from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from .models import TeamMember
from .models import TeamMember, ReporterDesignation
import uuid


def join_choice(request):
    """सदस्य (₹120) और पत्रकार के लिए अलग-अलग विकल्प दिखाने वाला पेज"""
    return render(request, 'frontend/join_choice.html')


def join_member(request):
    """केवल ₹120 वार्षिक सदस्यता आवेदन फॉर्म"""
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        father_name = request.POST.get('father_name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        blood_group = request.POST.get('blood_group', '').strip()
        village = request.POST.get('village', '').strip()
        tehsil = request.POST.get('tehsil', '').strip()
        district = request.POST.get('district', 'कटनी').strip()
        state = request.POST.get('state', 'मध्य प्रदेश').strip()
        full_address = request.POST.get('full_address', '').strip()
        photo = request.FILES.get('photo')
        payment_screenshot = request.FILES.get('payment_screenshot')

        # payment_screenshot ko compulsory check se hata diya gaya hai
        if not (full_name and mobile and village and tehsil and photo):
            messages.error(request, 'कृपया सभी ज़रूरी जानकारी और अपनी फोटो अवश्य अपलोड करें!')
            return redirect('join_member')

        temp_id = f"PEND-{uuid.uuid4().hex[:8].upper()}"

        TeamMember.objects.create(
            role='member',
            status='pending',
            card_number=temp_id,
            full_name=full_name,
            father_name=father_name,
            mobile=mobile,
            blood_group=blood_group,
            photo=photo,
            payment_amount=120,
            payment_screenshot=payment_screenshot,  # Optional (agar nahi diya to None save hoga)
            village=village,
            tehsil=tehsil,
            district=district,
            state=state,
            full_address=full_address,
            designation='वार्षिक सदस्य',
        )
        messages.success(
            request,
            f'धन्यवाद {full_name}! आपका ₹120 वार्षिक सदस्यता आवेदन प्राप्त हो गया है। पेमेंट की पुष्टि होने के बाद एडमिन अप्रूवल मिलते ही आपका डिजिटल ID कार्ड और प्रमाण पत्र सक्रिय हो जाएगा।'
        )
        return redirect('join_member')

    return render(request, 'frontend/join_member.html')

def join_reporter(request):
    """केवल पत्रकार / संवाददाता आवेदन फॉर्म"""
    designations = ReporterDesignation.objects.all()

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        father_name = request.POST.get('father_name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        blood_group = request.POST.get('blood_group', '').strip()
        village = request.POST.get('village', '').strip()
        tehsil = request.POST.get('tehsil', '').strip()
        district = request.POST.get('district', 'कटनी').strip()
        state = request.POST.get('state', 'मध्य प्रदेश').strip()
        work_area = request.POST.get('work_area', '').strip()
        designation_val = request.POST.get('designation', 'संवाददाता (Correspondent)').strip()
        full_address = request.POST.get('full_address', '').strip()
        photo = request.FILES.get('photo')
        id_proof = request.FILES.get('id_proof')

        if not (full_name and mobile and village and tehsil and photo and id_proof):
            messages.error(request, 'कृपया सभी ज़रूरी जानकारी, फोटो और पहचान पत्र अवश्य अपलोड करें!')
            return redirect('join_reporter')

        TeamMember.objects.create(
            role='reporter',
            status='pending',
            card_number=None,
            full_name=full_name,
            father_name=father_name,
            mobile=mobile,
            blood_group=blood_group,
            photo=photo,
            id_proof=id_proof,
            village=village,
            tehsil=tehsil,
            district=district,
            state=state,
            work_area=work_area,
            full_address=full_address,
            designation=designation_val,
        )
        messages.success(
            request,
            f'धन्यवाद {full_name}! आपका पत्रकार आवेदन ({designation_val}) प्राप्त हो गया है। सत्यापन के बाद आपका प्रेस ID कार्ड जारी होगा।'
        )
        return redirect('join_reporter')

    return render(request, 'frontend/join_reporter.html', {'designations': designations})


def search_id_card(request):
    query = request.GET.get('q', '').strip()
    member = None
    not_found = False
    if query:
        member = TeamMember.objects.filter(mobile=query, status='approved').first() or TeamMember.objects.filter(card_number__iexact=query, status='approved').first()
        if not member:
            not_found = True
    return render(request, 'frontend/search_card.html', {
        'member': member,
        'query': query,
        'not_found': not_found,
    })


def view_id_card(request, card_number):
    member = get_object_or_404(TeamMember, card_number=card_number, status='approved')
    verify_url = request.build_absolute_uri(f"/team/verify/{member.verify_token}/")
    return render(request, 'frontend/id_card.html', {
        'member': member,
        'verify_url': verify_url,
    })


def view_certificate(request, card_number):
    member = get_object_or_404(TeamMember, card_number=card_number, status='approved', role='member')
    return render(request, 'frontend/member_certificate.html', {'member': member})


def view_joining_letter(request, card_number):
    member = get_object_or_404(TeamMember, card_number=card_number, status='approved', role='reporter')
    return render(request, 'frontend/joining_letter.html', {'member': member})


def view_pro_letter(request, card_number):
    member = get_object_or_404(TeamMember, card_number=card_number, status='approved', role='reporter')
    return render(request, 'frontend/pro_letter.html', {'member': member})


def verify_card(request, token):
    member = get_object_or_404(TeamMember, verify_token=token)
    return render(request, 'frontend/verify_card.html', {'member': member})


def team_directory(request):
    role_filter = request.GET.get('role', 'all').strip()
    state_query = request.GET.get('state', '').strip()
    district_query = request.GET.get('district', '').strip()
    location_query = request.GET.get('gaon', '').strip()
    name_query = request.GET.get('q', '').strip()

    all_approved = TeamMember.objects.filter(status='approved').order_by('-joined_at')
    total_reporters = all_approved.filter(role='reporter').count()
    total_members = all_approved.filter(role='member').count()

    team_qs = all_approved
    if role_filter in ('reporter', 'member'):
        team_qs = team_qs.filter(role=role_filter)
    if state_query:
        team_qs = team_qs.filter(state__icontains=state_query)
    if district_query:
        team_qs = team_qs.filter(district__icontains=district_query)
    if location_query:
        team_qs = team_qs.filter(Q(village__icontains=location_query) | Q(tehsil__icontains=location_query))
    if name_query:
        # सुरक्षा: पब्लिक सर्च केवल नाम या कार्ड नंबर से हो, मोबाइल नंबर लीक न हो
        team_qs = team_qs.filter(Q(full_name__icontains=name_query) | Q(card_number__icontains=name_query))

    return render(request, 'frontend/team_directory.html', {
        'team_members': team_qs,
        'role_filter': role_filter,
        'state_query': state_query,
        'district_query': district_query,
        'location_query': location_query,
        'name_query': name_query,
        'total_reporters': total_reporters,
        'total_members': total_members,
    })

