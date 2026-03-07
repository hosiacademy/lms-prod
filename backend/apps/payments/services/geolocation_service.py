# apps/payments/services/geolocation_service.py
"""
IP-based Geolocation Service for African Countries
Uses MaxMind GeoLite2 database to detect user's country from IP address
"""
import logging
import socket
from typing import Optional, Dict, Any
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

logger = logging.getLogger(__name__)


class GeoLocationService:
    """
    Service for detecting user's country from IP address
    
    Usage:
        geo_service = GeoLocationService()
        country_code = geo_service.get_country_from_ip('197.80.0.1')
        # Returns: 'ZW' (Zimbabwe)
    """
    
    # African IP ranges - major ISPs and mobile networks by country
    # This is a fallback when GeoLite2 database is not available
    AFRICAN_IP_RANGES = {
        # Zimbabwe
        'ZW': [
            '197.80.', '197.242.', '197.251.', '197.252.',  # Econet/EcoCash
            '41.66.', '41.67.', '41.74.', '41.75.',  # TelOne
            '154.72.', '154.73.',  # Net*One
            '196.42.', '196.43.',  # Liquid Telecom
        ],
        # South Africa
        'ZA': [
            '41.0.', '41.76.', '41.77.', '41.78.', '41.79.',  # Telkom
            '105.0.', '105.1.', '105.2.',  # MTN
            '196.10.', '196.11.', '196.25.',  # Vodacom
            '197.84.', '197.85.', '197.86.', '197.87.',  # Cell C
            '154.0.', '154.1.', '154.2.',  # Rain
        ],
        # Nigeria
        'NG': [
            '41.184.', '41.185.', '41.186.', '41.187.', '41.188.', '41.189.', '41.190.', '41.191.',  # MTN
            '105.112.', '105.113.', '105.114.', '105.115.',  # Airtel
            '197.149.', '197.150.', '197.151.', '197.152.', '197.153.', '197.154.', '197.155.',  # Globacom
            '196.46.', '196.47.', '196.48.', '196.49.',  # 9mobile
        ],
        # Kenya
        'KE': [
            '41.88.', '41.89.', '41.90.', '41.91.',  # Safaricom/M-Pesa
            '105.27.', '105.28.', '105.29.', '105.30.', '105.31.',  # Airtel
            '154.156.', '154.157.', '154.158.', '154.159.',  # Telkom
            '196.201.', '196.202.', '196.203.', '196.204.', '196.205.', '196.206.', '196.207.',  # Safaricom
        ],
        # Ghana
        'GH': [
            '41.68.', '41.69.', '41.70.', '41.71.', '41.72.', '41.73.',  # MTN
            '102.176.', '102.177.', '102.178.', '102.179.',  # AirtelTigo
            '154.160.', '154.161.', '154.162.', '154.163.',  # Vodafone
            '197.255.', '196.216.', '196.217.',  # Glo
        ],
        # Egypt
        'EG': [
            '41.32.', '41.33.', '41.34.', '41.35.', '41.36.', '41.37.',  # Telecom Egypt
            '156.194.', '156.195.', '156.196.', '156.197.',  # Vodafone
            '196.128.', '196.129.', '196.130.', '196.131.', '196.132.', '196.133.', '196.134.', '196.135.',  # Orange
        ],
        # Tanzania
        'TZ': [
            '41.84.', '41.85.', '41.86.', '41.87.',  # Vodacom
            '102.216.', '102.217.', '102.218.', '102.219.',  # Airtel
            '154.72.', '154.73.', '154.74.', '154.75.',  # Tigo
            '196.248.', '196.249.', '196.250.', '196.251.',  # Halotel
        ],
        # Uganda
        'UG': [
            '41.192.', '41.193.', '41.194.', '41.195.', '41.196.', '41.197.', '41.198.', '41.199.',  # MTN
            '102.24.', '102.25.', '102.26.', '102.27.',  # Airtel
            '154.116.', '154.117.', '154.118.', '154.119.',  # Africell
            '196.43.', '196.44.', '196.45.', '196.46.',  # UTTL
        ],
        # Ethiopia
        'ET': [
            '41.56.', '41.57.', '41.58.', '41.59.',  # Ethio Telecom
            '102.188.', '102.189.', '102.190.', '102.191.',  # Safaricom
            '196.188.', '196.189.', '196.190.', '196.191.',  # Ethio Telecom
        ],
        # Morocco
        'MA': [
            '41.140.', '41.141.', '41.142.', '41.143.',  # Maroc Telecom
            '105.128.', '105.129.', '105.130.', '105.131.',  # Orange
            '196.200.', '196.201.', '196.202.', '196.203.',  # Inwi
        ],
        # Algeria
        'DZ': [
            '41.96.', '41.97.', '41.98.', '41.99.',  # Algérie Télécom
            '105.96.', '105.97.', '105.98.', '105.99.',  # Mobilis
            '196.128.', '196.129.', '196.130.', '196.131.',  # Djezzy
        ],
        # Tunisia
        'TN': [
            '41.228.', '41.229.', '41.230.', '41.231.',  # Tunisie Telecom
            '105.232.', '105.233.', '105.234.', '105.235.',  # Ooredoo
            '196.200.', '196.201.', '196.202.', '196.203.',  # Orange
        ],
        # Senegal
        'SN': [
            '41.80.', '41.81.', '41.82.', '41.83.',  # Orange
            '102.132.', '102.133.', '102.134.', '102.135.',  # Free
            '196.1.196.', '196.1.197.', '196.1.198.', '196.1.199.',  # Expresso
        ],
        # Côte d'Ivoire
        'CI': [
            '41.200.', '41.201.', '41.202.', '41.203.', '41.204.', '41.205.', '41.206.', '41.207.',  # MTN
            '102.68.', '102.69.', '102.70.', '102.71.',  # Orange
            '196.10.', '196.11.', '196.12.', '196.13.',  # Moov
        ],
        # Cameroon
        'CM': [
            '41.208.', '41.209.', '41.210.', '41.211.',  # MTN
            '102.244.', '102.245.', '102.246.', '102.247.',  # Orange
            '196.207.', '196.208.', '196.209.', '196.210.',  # Camtel
        ],
        # Rwanda
        'RW': [
            '41.220.', '41.221.', '41.222.', '41.223.',  # MTN
            '102.212.', '102.213.', '102.214.', '102.215.',  # Airtel
            '154.116.', '154.117.', '154.118.', '154.119.',  # Rwandatel
        ],
        # Zambia
        'ZM': [
            '41.224.', '41.225.', '41.226.', '41.227.',  # MTN
            '102.120.', '102.121.', '102.122.', '102.123.',  # Airtel
            '154.120.', '154.121.', '154.122.', '154.123.',  # Zamtel
        ],
        # Mozambique
        'MZ': [
            '41.240.', '41.241.', '41.242.', '41.243.',  # Vodacom
            '102.176.', '102.177.', '102.178.', '102.179.',  # Movitel
            '196.16.', '196.17.', '196.18.', '196.19.',  # Tmcel
        ],
        # Botswana
        'BW': [
            '41.184.', '41.185.', '41.186.', '41.187.',  # Mascom
            '102.216.', '102.217.', '102.218.', '102.219.',  # Orange
            '168.167.', '168.168.', '168.169.', '168.170.',  # Botswana Telecom
        ],
        # Namibia
        'NA': [
            '41.184.', '41.185.', '41.186.', '41.187.',  # MTC
            '102.132.', '102.133.', '102.134.', '102.135.',  # Telecom Namibia
            '196.32.', '196.33.', '196.34.', '196.35.',  # TN Mobile
        ],
        # Angola
        'AO': [
            '41.224.', '41.225.', '41.226.', '41.227.',  # Unitel
            '102.176.', '102.177.', '102.178.', '102.179.',  # Africell
            '196.10.', '196.11.', '196.12.', '196.13.',  # Movicel
        ],
        # Malawi
        'MW': [
            '41.76.', '41.77.', '41.78.', '41.79.',  # TNM
            '102.164.', '102.165.', '102.166.', '102.167.',  # Airtel
            '154.120.', '154.121.', '154.122.', '154.123.',  # Malawi Telecom
        ],
    }
    
    def __init__(self):
        self._reader = None
        self._geoip_path = getattr(settings, 'GEOIP_PATH', None)
        self._initialize_geoip()
    
    def _initialize_geoip(self):
        """Initialize GeoIP2 reader if database is available"""
        if not self._geoip_path:
            logger.warning("GEOIP_PATH not set in settings. Using fallback IP ranges.")
            return
        
        try:
            import geoip2.database
            self._reader = geoip2.database.Reader(self._geoip_path)
            logger.info(f"GeoIP2 database loaded from {self._geoip_path}")
        except ImportError:
            logger.error("geoip2 package not installed. Install with: pip install geoip2")
        except FileNotFoundError:
            logger.error(f"GeoIP2 database not found at {self._geoip_path}")
        except Exception as e:
            logger.error(f"Error loading GeoIP2 database: {e}")
    
    def get_country_from_ip(self, ip_address: str) -> Optional[str]:
        """
        Get country code from IP address
        
        Args:
            ip_address: IPv4 or IPv6 address string
            
        Returns:
            ISO 3166-1 alpha-2 country code (e.g., 'US', 'ZW', 'KE')
            or None if country cannot be determined
        """
        if not ip_address:
            return None
        
        # Validate IP address
        try:
            socket.inet_aton(ip_address.split(':')[0])  # Handle IPv4-mapped IPv6
        except socket.error:
            logger.warning(f"Invalid IP address: {ip_address}")
            return None
        
        # Try GeoIP2 first
        if self._reader:
            try:
                response = self._reader.country(ip_address)
                country_code = response.country.iso_code
                if country_code:
                    return country_code
            except Exception as e:
                logger.debug(f"GeoIP2 lookup failed for {ip_address}: {e}")
        
        # Fallback to African IP ranges
        return self._get_country_from_fallback(ip_address)
    
    def _get_country_from_fallback(self, ip_address: str) -> Optional[str]:
        """
        Fallback method using known African IP ranges
        
        Args:
            ip_address: IPv4 address string
            
        Returns:
            Country code or None
        """
        # Get first 2-3 octets for matching
        ip_prefix = '.'.join(ip_address.split('.')[:3])
        ip_prefix_2 = '.'.join(ip_address.split('.')[:2]) + '.'
        
        for country_code, prefixes in self.AFRICAN_IP_RANGES.items():
            for prefix in prefixes:
                if ip_prefix.startswith(prefix.rstrip('.')) or ip_prefix_2.startswith(prefix):
                    logger.debug(f"IP {ip_address} matched to {country_code} via fallback")
                    return country_code
        
        return None
    
    def get_location_details(self, ip_address: str) -> Dict[str, Any]:
        """
        Get detailed location information from IP address
        
        Args:
            ip_address: IP address string
            
        Returns:
            Dictionary with country, city, timezone, etc.
        """
        result = {
            'country_code': None,
            'country_name': None,
            'city': None,
            'region': None,
            'timezone': None,
            'latitude': None,
            'longitude': None,
            'is_african': False,
        }
        
        if not ip_address or not self._reader:
            # Try fallback for country code only
            country_code = self._get_country_from_fallback(ip_address)
            if country_code:
                result['country_code'] = country_code
                result['is_african'] = True
            return result
        
        try:
            response = self._reader.city(ip_address)
            
            result['country_code'] = response.country.iso_code
            result['country_name'] = response.country.name
            result['city'] = response.city.name
            result['region'] = response.subdivisions.most_specific.name
            result['timezone'] = response.location.time_zone
            result['latitude'] = response.location.latitude
            result['longitude'] = response.location.longitude
            
            # Check if African country
            african_countries = set(self.AFRICAN_IP_RANGES.keys())
            result['is_african'] = result['country_code'] in african_countries
            
        except Exception as e:
            logger.error(f"Error getting location details for {ip_address}: {e}")
            # Try fallback
            country_code = self._get_country_from_fallback(ip_address)
            if country_code:
                result['country_code'] = country_code
                result['is_african'] = True
        
        return result
    
    def is_african_ip(self, ip_address: str) -> bool:
        """
        Check if IP address is from an African country
        
        Args:
            ip_address: IP address string
            
        Returns:
            True if African, False otherwise
        """
        country_code = self.get_country_from_ip(ip_address)
        if not country_code:
            return False
        
        return country_code in self.AFRICAN_IP_RANGES
    
    def close(self):
        """Close GeoIP2 reader"""
        if self._reader:
            self._reader.close()


# Singleton instance
geo_location_service = GeoLocationService()


# ==================== BACKWARD COMPATIBILITY ====================
# Legacy GeolocationService class for existing code compatibility

class GeolocationService:
    """
    Legacy GeolocationService class for backward compatibility
    Provides static methods for existing code
    """
    
    @staticmethod
    def get_country_from_request(request):
        """Get country code from request IP"""
        ip = GeolocationService.get_client_ip(request)
        return geo_location_service.get_country_from_ip(ip)
    
    @staticmethod
    def get_location_from_request(request):
        """Get full location data from request IP"""
        ip = GeolocationService.get_client_ip(request)
        location = geo_location_service.get_location_details(ip)
        
        # Get currency for country
        country = location.get('country_code', 'ZW')
        currency = GeolocationService.get_currency_from_country(country)
        
        location['currency'] = currency
        location['ip_address'] = ip
        return location
    
    @staticmethod
    def get_client_ip(request):
        """Extract client IP from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '')
    
    @staticmethod
    def get_currency_from_country(country_code):
        """Map country code to currency"""
        currency_map = {
            'ZW': 'USD',
            'KE': 'KES',
            'NG': 'NGN',
            'ZA': 'ZAR',
            'GH': 'GHS',
            'EG': 'EGP',
            'TZ': 'TZS',
            'UG': 'UGX',
            'ET': 'ETB',
            'RW': 'RWF',
            'ZM': 'ZMW',
            'SN': 'XOF',
            'CI': 'XOF',
            'CM': 'XAF',
            'MA': 'MAD',
            'DZ': 'DZD',
            'TN': 'TND',
            'MZ': 'MZN',
            'BW': 'BWP',
            'NA': 'NAD',
            'AO': 'AOA',
            'MW': 'MWK',
            'US': 'USD',
            'GB': 'GBP',
            'EU': 'EUR',
            'FR': 'EUR',
        }
        return currency_map.get(country_code, 'USD')
    
    @staticmethod
    def get_country_and_currency_from_request(request):
        """Get both country and currency from request"""
        country = GeolocationService.get_country_from_request(request)
        currency = GeolocationService.get_currency_from_country(country)
        return country, currency
