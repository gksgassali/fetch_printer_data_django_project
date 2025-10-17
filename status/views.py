from rest_framework.decorators import api_view
from rest_framework.response import Response
from .snmp_utils import fetch_snmp


# @api_view(['GET'])
# def printer_status(request):
#     ip = '92.168.4.16'  # change to your printer's IP

#     return Response({
#         'print_count': fetch_snmp(ip, '1.3.6.1.2.1.43.10.2.1.4.1.1'),
#         'toner_level_black': fetch_snmp(ip, '1.3.6.1.2.1.43.11.1.1.9.1.1'),
#         'cartridge_status': fetch_snmp(ip, '1.3.6.1.2.1.43.11.1.1.6.1.1'),
#         'paper_tray_1_count': fetch_snmp(ip, '1.3.6.1.2.1.43.8.2.1.10.1.1')
#     })



# @api_view(['GET'])
# def printer_status(request):
#     ip = '192.168.4.16'  # Replace with your printer's IP

#     return Response({
#         'print_count': fetch_snmp(ip, '1.3.6.1.2.1.43.10.2.1.4.1.1'),
#         'toner_level_black': fetch_snmp(ip, '1.3.6.1.2.1.43.11.1.1.9.1.1'),
#         'cartridge_status': fetch_snmp(ip, '1.3.6.1.2.1.43.11.1.1.6.1.1'),
#         'paper_tray_1_count': fetch_snmp(ip, '1.3.6.1.2.1.43.8.2.1.10.1.1')
#     })



@api_view(['GET'])
def printer_status(request):
    ip = '10.10.1.186'  
    # ip = '192.168.3.16'
    community = 'public'
    print("ip",ip)
    # SNMP fetch
    print_count = fetch_snmp(ip, '1.3.6.1.2.1.43.10.2.1.4.1.1', community)
    toner_level = fetch_snmp(ip, '1.3.6.1.2.1.43.11.1.1.9.1.1', community)
    # toner_level = fetch_snmp(ip, '1.3.6.1.2.1.43.11.1.1.4', community)
    cartridge_model = fetch_snmp(ip, '1.3.6.1.2.1.43.11.1.1.6.1.1', community)
    tray_level = fetch_snmp(ip, '1.3.6.1.2.1.43.8.2.1.10.1.1', community)         # Current paper level (often unreliable)
    tray_capacity = fetch_snmp(ip, '1.3.6.1.2.1.43.8.2.1.9.1.1', community)  
    error_log = fetch_snmp(ip, '1.3.6.1.2.1.43.18.1', community)    # Max capacity
    print("tray_level",tray_level)
    print("tray_capacity",tray_capacity)
    print("print_count",print_count)
    print("cartridge_model",cartridge_model)
    print("tray_capacity",tray_capacity)
    print("toner_level",toner_level)
    print("error_log",error_log)
    # Convert and clean values
    try:
        total_pages = int(print_count)
    except:
        total_pages = -1

    try:
        toner_percent = int(toner_level)
    except:
        toner_percent = -1

    try:
        paper_level = int(tray_level)
    except:
        paper_level = -3  # Canon often returns -3 for unknown

    try:
        tray_max = int(tray_capacity)
    except:
        tray_max = 250  # Default to common tray size

    # Interpret toner
    if toner_percent == -1:
        toner_status = "Unknown"
    elif toner_percent == 0:
        toner_status = "Empty"
    elif toner_percent < 20:
        toner_status = "Low"
    elif toner_percent < 60:
        toner_status = "Medium"
    else:
        toner_status = "Full"

    # Interpret tray
    if paper_level in [-1, -3]:
        tray_status = "Unknown"
        approx_paper = "Unknown"
    elif paper_level == 0:
        tray_status = "OK"
        approx_paper = tray_max
    else:
        tray_status = "Low"
        approx_paper = int((paper_level / 100) * tray_max)

    # Decode cartridge model if it's a string like b'NPG-59...'
    if isinstance(cartridge_model, str) and cartridge_model.startswith("b'"):
        try:
            cartridge_model = eval(cartridge_model).decode('utf-8')
        except:
            cartridge_model = cartridge_model

    return Response({
        "total_pages_printed": total_pages,
        "toner_level_black_percent": toner_percent,
        "toner_status": toner_status,
        "cartridge_model": cartridge_model,
        "tray_1_status": tray_status,
        "tray_1_approx_paper_count": approx_paper,
        "tray_1_max_capacity": tray_max,
        "error_log": error_log
    })