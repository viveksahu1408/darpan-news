from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import TeamMember


def join_team(request):
    if request.method == 'POST':
        role = request.POST.get('role', 'member')
        full_name = request.POST.get('full_name', '').strip()
        father_name = request.POST.get('father_name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        blood_group = request.POST.get('blood_group', '').strip()
        village = request.POST.get('village', '').strip()
        tehsil = request.POST.get('tehsil', '').strip()
        district = request.POST.get('district', 'कटनी').strip()
        full_address = request.POST.get('full_address', '').strip()
        photo = request.FILES.get('photo')
        id_proof = request.FILES.get('id_proof')

        if not (full_name and mobile and village and tehsil and photo):
            messages.error(request, 'कृपया सभी ज़रूरी जानकारी और फोटो अपलोड करें!')
            return redirect('join_team')

        # Member turant approve hoga; Reporter ke liye Admin approval lagega
        status = 'approved' if role == 'member' else 'pending'
        designation = 'सक्रिय सदस्य' if role == 'member' else f'संवाददाता ({tehsil})'

        member = TeamMember.objects.create(
            role=role,
            status=status,
            full_name=full_name,
            father_name=father_name,
            mobile=mobile,
            blood_group=blood_group,
            photo=photo,
            id_proof=id_proof,
            village=village,
            tehsil=tehsil,
            district=district,
            full_address=full_address,
            designation=designation,
        )

        if role == 'member':
            return redirect('view_id_card', card_number=member.card_number)
        else:
            messages.success(
                request,
                f'धन्यवाद {full_name}! आपका रिपोर्टर आवेदन प्राप्त हो गया है। एडमिन वेरिफिकेशन के बाद आपका प्रेस आईडी कार्ड जारी होगा।'
            )
            return redirect('join_team')

    return render(request, 'frontend/join.html')


def search_id_card(request):
    query = request.GET.get('q', '').strip()
    member = None
    not_found = False
    if query:
        member = TeamMember.objects.filter(mobile=query).first() or TeamMember.objects.filter(card_number__iexact=query).first()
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


def verify_card(request, token):
    member = get_object_or_404(TeamMember, verify_token=token)
    return render(request, 'frontend/verify_card.html', {'member': member})