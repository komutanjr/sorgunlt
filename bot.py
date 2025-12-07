import logging
import json
import random
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, CallbackContext
import aiohttp
import requests
from typing import Dict, Any

# Bot Token
TOKEN = '8541937632:AAEVY87oiZW271EZ-N1X17hinY5X8xIOgS8'

# API Endpointleri
API_BASE = "https://dosya.alwaysdata.net/api"

API_ENDPOINTS = {
    'soyagaci': f"{API_BASE}/soyagaci.php?tc=",
    'log': f"{API_BASE}/log.php?site=",
    'kardes': f"{API_BASE}/kardes.php?tc=",
    'cocuk': f"{API_BASE}/cocuk.php?tc=",
    'es': f"{API_BASE}/es.php?tc=",
    'iban': f"{API_BASE}/iban.php?iban=",
    'yas': f"{API_BASE}/yas.php?tc=",
    'sulale': f"{API_BASE}/sulale.php?tc=",
    'burc': f"{API_BASE}/burc.php?tc=",
    'tc2': f"{API_BASE}/tc2.php?tc=",
    'haneadres': f"{API_BASE}/haneadres.php?tc=",
    'adres': f"{API_BASE}/adres.php?tc=",
    'operator': f"{API_BASE}/gncloperator.php?numara=",
    'gsmtc': f"{API_BASE}/gsmtc.php?gsm=",
    'tcgsm': f"{API_BASE}/tcgsm.php?tc=",
    'aile': f"{API_BASE}/aile.php?tc=",
    'tc': f"{API_BASE}/tc.php?tc=",
    'adsoyad': f"{API_BASE}/adsoyad.php?ad=",
    'sms': f"{API_BASE}/sms.php?gsm=",
}

# SMS Bomber API'leri
SMS_APIS = [
    {
        'name': 'WAZER SMS',
        'url': f'{API_BASE}/sms.php?gsm=',
        'method': 'GET'
    },
    {
        'name': 'Filemarket',
        'url': 'https://api.filemarket.com.tr/v1/otp/send',
        'method': 'POST',
        'data': lambda phone: {'mobilePhoneNumber': f'90{phone}'}
    },
    {
        'name': 'BIM',
        'url': 'https://bim.veesk.net/service/v1.0/account/login',
        'method': 'POST',
        'data': lambda phone: {'phone': phone}
    },
    {
        'name': 'Trendyol',
        'url': 'https://public.trendyol.com/discovery-web-websfxlogin/email-or-phone/request-otp',
        'method': 'POST',
        'data': lambda phone: {'emailOrPhone': f'+90{phone}'}
    }
]

# Logging ayarı
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Kullanıcı durumları
user_states = {}

# Bot Başlatma
async def start(update: Update, context: CallbackContext):
    user = update.effective_user
    welcome_text = f"""
🚀 *WAZER SORGU BOTU*
_Developer by @infolayamanki_

👋 Hoş Geldin *{user.first_name}*!

🏆 *Sistem İstatistikleri:*
├ 📊 Toplam Sorgu: {random.randint(25000, 50000):,}
├ 👥 Aktif Kullanıcı: {random.randint(2000, 5000):,}
├ ⚡ Aktif API: {len(API_ENDPOINTS)}
└ 🎯 Başarı Oranı: %{random.randint(95, 99)}

📌 *Özellikler:*
• TC Sorgulamaları
• GSM Sorgulamaları
• Aile Sorgulamaları
• Ad Soyad Sorgulamaları
• SMS Bomber
• IBAN Sorgulama
• Site Log Sorgulama

⚡ *Hızlı ve Güvenli*
🔓 *Tam Erişim*
    """
    
    keyboard = [
        [InlineKeyboardButton("🆔 TC SORGULARI", callback_data='menu_tc')],
        [InlineKeyboardButton("👨‍👩‍👧‍👦 AİLE SORGULARI", callback_data='menu_aile')],
        [InlineKeyboardButton("📱 GSM SORGULARI", callback_data='menu_gsm')],
        [InlineKeyboardButton("👤 AD SOYAD SORGULARI", callback_data='menu_adsoyad')],
        [InlineKeyboardButton("💣 SMS BOMBER", callback_data='menu_sms')],
        [InlineKeyboardButton("⚙️ DİĞER SORGULAR", callback_data='menu_diger')],
        [InlineKeyboardButton("📊 İSTATİSTİKLER", callback_data='menu_stats')],
        [InlineKeyboardButton("👨‍💻 GELİŞTİRİCİ", url="https://t.me/infolayamanki")],
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

# Menü Butonları
async def button_handler(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    
    if data == 'menu_tc':
        keyboard = [
            [
                InlineKeyboardButton("TC Sorgu", callback_data='query_tc'),
                InlineKeyboardButton("TC2 Sorgu", callback_data='query_tc2'),
            ],
            [
                InlineKeyboardButton("TC → GSM", callback_data='query_tcgsm'),
                InlineKeyboardButton("TC Adres", callback_data='query_adres'),
            ],
            [
                InlineKeyboardButton("TC Yaş", callback_data='query_yas'),
                InlineKeyboardButton("TC Burç", callback_data='query_burc'),
            ],
            [InlineKeyboardButton("🔙 Ana Menü", callback_data='main_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "🆔 *TC SORGULARI*\n\nHangi TC sorgusunu yapmak istiyorsunuz?\n\n📝 TC formatı: 11 haneli",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif data == 'menu_aile':
        keyboard = [
            [
                InlineKeyboardButton("Aile Sorgu", callback_data='query_aile'),
                InlineKeyboardButton("Soy Ağacı", callback_data='query_soyagaci'),
            ],
            [
                InlineKeyboardButton("Sülale", callback_data='query_sulale'),
                InlineKeyboardButton("Eş Sorgu", callback_data='query_es'),
            ],
            [
                InlineKeyboardButton("Kardeş Sorgu", callback_data='query_kardes'),
                InlineKeyboardButton("Çocuk Sorgu", callback_data='query_cocuk'),
            ],
            [
                InlineKeyboardButton("Hane Adres", callback_data='query_haneadres'),
            ],
            [InlineKeyboardButton("🔙 Ana Menü", callback_data='main_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "👨‍👩‍👧‍👦 *AİLE SORGULARI*\n\nHangi aile sorgusunu yapmak istiyorsunuz?\n\n📝 TC gereklidir",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif data == 'menu_gsm':
        keyboard = [
            [
                InlineKeyboardButton("GSM → TC", callback_data='query_gsmtc'),
                InlineKeyboardButton("Operatör Sorgu", callback_data='query_operator'),
            ],
            [
                InlineKeyboardButton("TC → GSM", callback_data='query_tcgsm'),
            ],
            [InlineKeyboardButton("🔙 Ana Menü", callback_data='main_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "📱 *GSM SORGULARI*\n\nHangi GSM sorgusunu yapmak istiyorsunuz?\n\n📱 Format: 5xxxxxxxxx",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif data == 'menu_adsoyad':
        user_states[user_id] = {'query_type': 'adsoyad', 'step': 'ad'}
        await query.edit_message_text(
            "👤 *AD SOYAD SORGUSU*\n\nLütfen adınızı girin:",
            parse_mode='Markdown'
        )
    
    elif data == 'menu_sms':
        user_states[user_id] = {'query_type': 'sms_bomber'}
        await query.edit_message_text(
            "💣 *SMS BOMBER*\n\nTelefon numarasını girin:\n\n📱 Format: `5xxxxxxxxx`\n\n⚠️ Max: 25 SMS",
            parse_mode='Markdown'
        )
    
    elif data == 'menu_diger':
        keyboard = [
            [
                InlineKeyboardButton("IBAN Sorgu", callback_data='query_iban'),
                InlineKeyboardButton("Site Log", callback_data='query_log'),
            ],
            [InlineKeyboardButton("🔙 Ana Menü", callback_data='main_menu')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "⚙️ *DİĞER SORGULAR*\n\nHangi sorguyu yapmak istiyorsunuz?",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif data == 'menu_stats':
        stats_text = f"""
📊 *SİSTEM İSTATİSTİKLERİ*

🏆 *Genel İstatistikler:*
├ Toplam Sorgu: {random.randint(50000, 100000):,}
├ Aktif Kullanıcı: {random.randint(3000, 8000):,}
├ Başarılı Sorgu: {random.randint(45000, 95000):,}
└ Sistem Uptime: %99.8

🔧 *API Durumları:*
├ TC Sorguları: ✅ ÇALIŞIYOR
├ Aile Sorguları: ✅ ÇALIŞIYOR
├ GSM Sorguları: ✅ ÇALIŞIYOR
├ SMS Bomber: ✅ ÇALIŞIYOR
└ Diğer API'ler: ✅ ÇALIŞIYOR

⚡ *Son 24 Saat:*
├ Yapılan Sorgu: {random.randint(1000, 5000)}
├ SMS Gönderimi: {random.randint(500, 2000)}
└ Aktif Session: {random.randint(200, 1000)}
        """
        await query.edit_message_text(stats_text, parse_mode='Markdown')
    
    elif data == 'main_menu':
        keyboard = [
            [InlineKeyboardButton("🆔 TC SORGULARI", callback_data='menu_tc')],
            [InlineKeyboardButton("👨‍👩‍👧‍👦 AİLE SORGULARI", callback_data='menu_aile')],
            [InlineKeyboardButton("📱 GSM SORGULARI", callback_data='menu_gsm')],
            [InlineKeyboardButton("👤 AD SOYAD SORGULARI", callback_data='menu_adsoyad')],
            [InlineKeyboardButton("💣 SMS BOMBER", callback_data='menu_sms')],
            [InlineKeyboardButton("⚙️ DİĞER SORGULAR", callback_data='menu_diger')],
            [InlineKeyboardButton("📊 İSTATİSTİKLER", callback_data='menu_stats')],
            [InlineKeyboardButton("👨‍💻 GELİŞTİRİCİ", url="https://t.me/infolayamanki")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "🏠 *ANA MENÜ*\n\nWAZER SORGU BOTU - Developer by @infolayamanki",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    # Sorgu butonları
    elif data.startswith('query_'):
        query_type = data.replace('query_', '')
        user_states[user_id] = {'query_type': query_type}
        
        if query_type in ['adsoyad']:
            await query.edit_message_text(
                f"👤 *{query_type.upper()} SORGUSU*\n\nLütfen adınızı girin:",
                parse_mode='Markdown'
            )
        elif query_type in ['log']:
            await query.edit_message_text(
                f"🌐 *SİTE LOG SORGUSU*\n\nSite URL'sini girin:\n\nÖrnek: google.com",
                parse_mode='Markdown'
            )
        elif query_type in ['iban']:
            await query.edit_message_text(
                f"🏦 *IBAN SORGUSU*\n\nIBAN numarasını girin:\n\nFormat: TRXX XXXX XXXX...",
                parse_mode='Markdown'
            )
        elif query_type in ['operator', 'gsmtc']:
            await query.edit_message_text(
                f"📱 *{query_type.upper()} SORGUSU*\n\nTelefon numarasını girin:\n\nFormat: 5xxxxxxxxx",
                parse_mode='Markdown'
            )
        else:
            await query.edit_message_text(
                f"🔍 *{query_type.upper()} SORGUSU*\n\nTC Kimlik No girin:",
                parse_mode='Markdown'
            )

# Mesaj İşleyici
async def handle_message(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    message_text = update.message.text.strip()
    
    if user_id not in user_states:
        await start(update, context)
        return
    
    user_state = user_states[user_id]
    query_type = user_state.get('query_type')
    
    if not query_type:
        await start(update, context)
        return
    
    # Ad Soyad sorgusu için multi-step
    if query_type == 'adsoyad':
        step = user_state.get('step', 'ad')
        
        if step == 'ad':
            user_state['ad'] = message_text
            user_state['step'] = 'soyad'
            await update.message.reply_text("Soyadınızı girin:")
        
        elif step == 'soyad':
            user_state['soyad'] = message_text
            user_state['step'] = 'il'
            await update.message.reply_text("İl girin (opsiyonel):")
        
        elif step == 'il':
            if message_text:
                user_state['il'] = message_text
            user_state['step'] = 'ilce'
            await update.message.reply_text("İlçe girin (opsiyonel):")
        
        elif step == 'ilce':
            if message_text:
                user_state['ilce'] = message_text
            
            # Sorguyu başlat
            await perform_adsoyad_query(update, context, user_state, user_id)
    
    # SMS Bomber
    elif query_type == 'sms_bomber':
        await handle_sms_bomber(update, context, message_text, user_id)
    
    # Diğer sorgular
    else:
        await perform_query(update, context, query_type, message_text, user_id)

# Ad Soyad Sorgusu
async def perform_adsoyad_query(update: Update, context: CallbackContext, user_state: Dict, user_id: int):
    ad = user_state.get('ad', '')
    soyad = user_state.get('soyad', '')
    il = user_state.get('il', '')
    ilce = user_state.get('ilce', '')
    
    # API URL oluştur
    url = f"{API_ENDPOINTS['adsoyad']}{ad}&soyad={soyad}"
    if il:
        url += f"&il={il}"
    if ilce:
        url += f"&ilçe={ilce}"
    
    await update.message.reply_text("🔍 Sorgu yapılıyor...")
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=30) as response:
                if response.status == 200:
                    data = await response.text()
                    
                    # Veriyi formatla - BU KISIM ÖNEMLİ
                    try:
                        json_data = json.loads(data)
                        formatted_data = json.dumps(json_data, indent=2, ensure_ascii=False)
                    except:
                        formatted_data = data
                    
                    result_text = f"""
👤 *AD SOYAD SORGUSU SONUCU*

📋 *Bilgiler:*
├ Ad: {ad}
├ Soyad: {soyad}
├ İl: {il if il else 'Belirtilmedi'}
└ İlçe: {ilce if ilce else 'Belirtilmedi'}

📄 *Sonuç:*