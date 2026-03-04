import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:intl/intl.dart';
import 'package:intl_phone_number_input/intl_phone_number_input.dart';

import '../../../data/models/masterclass.dart';
import '../../../core/services/currency_service.dart';
import '../../blocs/payment/payment_bloc.dart';
import '../../pages/onboarding/models/course_payment_models.dart';
import '../../pages/onboarding/models/payment_enums.dart';
import '../../pages/onboarding/widgets/sections/payment_logo.dart';
import '../payment_widgets.dart';

// Payment provider mapping by country
const Map<String, List<String>> countryPaymentProviders = {
  // East Africa
  'KE': ['M-Pesa', 'Flutterwave', 'PayPal', 'Bank Transfer'], // Kenya
  'TZ': ['M-Pesa', 'Airtel Money', 'Flutterwave'], // Tanzania
  'UG': ['MTN MoMo', 'Airtel Money', 'Flutterwave'], // Uganda
  'RW': ['MTN MoMo', 'Airtel Money'], // Rwanda
  'ET': ['HelloCash', 'Amole', 'CBE Birr'], // Ethiopia
  'BI': ['Lumicash', 'EcoCash'], // Burundi
  'DJ': ['Djibouti Telecom', 'Somali Money Transfer'], // Djibouti
  'ER': ['EriTel', 'Nedbank Eritrea'], // Eritrea
  'SS': ['MTN MoMo', 'Zain Cash'], // South Sudan
  'SO': ['Dahabshiil', 'SomTel'], // Somalia

  // West Africa
  'NG': ['Paystack', 'Flutterwave', 'Interswitch', 'Remita'], // Nigeria
  'GH': ['MTN MoMo', 'Vodafone Cash', 'AirtelTigo Money'], // Ghana
  'CI': ['Orange Money', 'MTN MoMo', 'Moov Money'], // Ivory Coast
  'SN': ['Orange Money', 'Free Money', 'Wave'], // Senegal
  'ML': ['Orange Money', 'Moov Money'], // Mali
  'BF': ['Orange Money', 'Moov Money'], // Burkina Faso
  'BJ': ['MTN MoMo', 'Moov Money'], // Benin
  'NE': ['Orange Money', 'Moov Money'], // Niger
  'TG': ['Moov Money', 'Togocel'], // Togo
  'GN': ['Orange Money', 'MTN MoMo'], // Guinea
  'GW': ['Orange Money', 'MTN MoMo'], // Guinea-Bissau
  'SL': ['Orange Money', 'Africell'], // Sierra Leone
  'LR': ['Orange Money', 'Lonestar Cell'], // Liberia
  'MR': ['Mauritel', 'Mattrans'], // Mauritania
  'GM': ['QCell', 'Gamcel'], // Gambia
  'CV': ['CVMóvel', 'Unitel T+'], // Cape Verde

  // Southern Africa
  'ZA': ['SnapScan', 'PayFast', 'FNB', 'Nedbank'], // South Africa
  'ZM': ['MTN MoMo', 'Airtel Money', 'Zamtel Kwacha'], // Zambia
  'ZW': ['EcoCash', 'OneMoney', 'Telecash'], // Zimbabwe
  'BW': ['Orange Money', 'BTC Mobile', 'Mascom MyZaka'], // Botswana
  'NA': ['Namibia Bank', 'MTC', 'TN Mobile'], // Namibia
  'MW': ['Airtel Money', 'TNM Mpamba'], // Malawi
  'MZ': ['m-Pesa', 'Vodacom M-Pesa'], // Mozambique
  'SZ': ['MTN MoMo', 'Eswatini Mobile'], // Eswatini
  'LS': ['EcoCash', 'Vodacom M-Pesa'], // Lesotho
  'MG': ['Orange Money', 'Airtel Money'], // Madagascar
  'MU': ['MCB Juice', 'MauBank'], // Mauritius
  'KM': ['Comores Telecom', 'Huri'], // Comoros
  'SC': ['Seychelles Savings Bank', 'Mauritius Commercial Bank'], // Seychelles

  // North Africa
  'EG': ['Fawry', 'Paymob', 'Vodafone Cash'], // Egypt
  'MA': ['CIH Bank', 'Attijariwafa Bank', 'BMCE'], // Morocco
  'DZ': ['Djazicarte', 'Carte Edahabia'], // Algeria
  'TN': ['Poste Tunisienne', 'Amen Bank', 'BIAT'], // Tunisia
  'LY': ['Libyan Post', 'Al Wahda Bank'], // Libya
  'SD': ['Bank of Khartoum', 'Zain Cash'], // Sudan

  // Central Africa
  'CM': ['MTN MoMo', 'Orange Money', 'Express Union'], // Cameroon
  'CD': ['Airtel Money', 'Orange Money', 'Vodacom M-Pesa'], // DR Congo
  'CG': ['MTN MoMo', 'Airtel Money'], // Congo
  'GA': ['Airtel Money', 'Moov Money'], // Gabon
  'GQ': ['GETESA', 'GEPetrol'], // Equatorial Guinea
  'CF': ['Orange Money', 'Moov Money'], // Central African Republic
  'TD': ['Tigo Cash', 'Airtel Money'], // Chad
  'AO': ['Unitel', 'Movicel'], // Angola
  'ST': ['Standard Bank', 'Banco Internacional'], // São Tomé and Príncipe
};
