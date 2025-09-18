#!/usr/bin/env python3
"""
Firewalla Gold Pro Configuration Puller

This script connects to your Firewalla Gold Pro via the MSP API and retrieves
configuration data including device information, network flows, and box details.

Requirements:
- Firewalla MSP account with personal access token
- Python 3.7+
- requests library

Usage:
    python firewalla_config_puller.py --config config.json
    python firewalla_config_puller.py --token YOUR_TOKEN --domain YOUR_DOMAIN
"""

import json
import argparse
import sys
import os
from datetime import datetime
from typing import Dict, List, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class FirewallaAPIClient:
    """Client for interacting with Firewalla MSP API"""
    
    def __init__(self, domain: str, token: str):
        """
        Initialize the Firewalla API client
        
        Args:
            domain: Your Firewalla MSP domain (e.g., 'api.firewalla.com')
            token: Your personal access token
        """
        self.domain = domain.rstrip('/')
        self.token = token
        self.session = self._create_session()
        
    def _create_session(self) -> requests.Session:
        """Create a requests session with retry strategy"""
        session = requests.Session()
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Set default headers
        session.headers.update({
            'Authorization': f'Token {self.token}',
            'Content-Type': 'application/json',
            'User-Agent': 'Firewalla-Config-Puller/1.0'
        })
        
        return session
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Make a request to the Firewalla API
        
        Args:
            endpoint: API endpoint (e.g., '/v2/boxes')
            params: Query parameters
            
        Returns:
            JSON response data
            
        Raises:
            requests.RequestException: If the request fails
        """
        url = f"https://{self.domain}{endpoint}"
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request to {url}: {e}")
            raise
    
    def get_boxes(self) -> List[Dict]:
        """
        Retrieve all Firewalla boxes associated with the account
        
        Returns:
            List of box information dictionaries
        """
        print("Fetching Firewalla boxes...")
        return self._make_request('/v2/boxes')
    
    def get_devices(self, box_id: str) -> List[Dict]:
        """
        Retrieve devices connected to a specific Firewalla box
        
        Args:
            box_id: The GID of the Firewalla box
            
        Returns:
            List of device information dictionaries
        """
        print(f"Fetching devices for box {box_id}...")
        return self._make_request('/v2/devices', params={'box': box_id})
    
    def get_flows(self, box_id: str, limit: int = 100) -> List[Dict]:
        """
        Retrieve network flows for a specific Firewalla box
        
        Args:
            box_id: The GID of the Firewalla box
            limit: Maximum number of flows to retrieve
            
        Returns:
            List of network flow dictionaries
        """
        print(f"Fetching network flows for box {box_id}...")
        return self._make_request('/v2/flows', params={'box': box_id, 'limit': limit})
    
    def get_alarms(self, box_id: str, limit: int = 100) -> List[Dict]:
        """
        Retrieve alarms for a specific Firewalla box
        
        Args:
            box_id: The GID of the Firewalla box
            limit: Maximum number of alarms to retrieve
            
        Returns:
            List of alarm dictionaries
        """
        print(f"Fetching alarms for box {box_id}...")
        return self._make_request('/v2/alarms', params={'box': box_id, 'limit': limit})
    
    def get_network_config(self, box_id: str) -> Dict:
        """
        Retrieve network configuration for a specific Firewalla box
        
        Args:
            box_id: The GID of the Firewalla box
            
        Returns:
            Network configuration dictionary
        """
        print(f"Fetching network configuration for box {box_id}...")
        return self._make_request(f'/v2/boxes/{box_id}/network')


class FirewallaConfigPuller:
    """Main class for pulling and organizing Firewalla configuration data"""
    
    def __init__(self, client: FirewallaAPIClient):
        self.client = client
        self.config_data = {}
    
    def pull_all_config(self, box_id: Optional[str] = None, output_dir: str = "firewalla_config") -> Dict:
        """
        Pull all configuration data from Firewalla
        
        Args:
            box_id: Specific box ID to pull config for (if None, pulls for all boxes)
            output_dir: Directory to save configuration files
            
        Returns:
            Complete configuration data dictionary
        """
        print("Starting Firewalla configuration pull...")
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Get all boxes
        boxes = self.client.get_boxes()
        self.config_data['boxes'] = boxes
        
        # Save boxes data
        self._save_json(boxes, os.path.join(output_dir, 'boxes.json'))
        
        # If specific box ID provided, only process that box
        if box_id:
            boxes = [box for box in boxes if box.get('gid') == box_id]
            if not boxes:
                print(f"Box ID {box_id} not found!")
                return self.config_data
        
        # Process each box
        for box in boxes:
            box_gid = box.get('gid')
            box_name = box.get('name', f'box_{box_gid}')
            
            print(f"\nProcessing box: {box_name} ({box_gid})")
            
            box_config = {
                'box_info': box,
                'devices': [],
                'flows': [],
                'alarms': [],
                'network_config': {}
            }
            
            try:
                # Get devices
                devices = self.client.get_devices(box_gid)
                box_config['devices'] = devices
                self._save_json(devices, os.path.join(output_dir, f'{box_name}_devices.json'))
                
                # Get network flows (limited to avoid overwhelming)
                flows = self.client.get_flows(box_gid, limit=1000)
                box_config['flows'] = flows
                self._save_json(flows, os.path.join(output_dir, f'{box_name}_flows.json'))
                
                # Get alarms
                alarms = self.client.get_alarms(box_gid, limit=1000)
                box_config['alarms'] = alarms
                self._save_json(alarms, os.path.join(output_dir, f'{box_name}_alarms.json'))
                
                # Get network configuration
                try:
                    network_config = self.client.get_network_config(box_gid)
                    box_config['network_config'] = network_config
                    self._save_json(network_config, os.path.join(output_dir, f'{box_name}_network.json'))
                except Exception as e:
                    print(f"Warning: Could not fetch network config for {box_name}: {e}")
                
            except Exception as e:
                print(f"Error processing box {box_name}: {e}")
                continue
            
            self.config_data[box_gid] = box_config
        
        # Save complete configuration
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        complete_config_file = os.path.join(output_dir, f'complete_config_{timestamp}.json')
        self._save_json(self.config_data, complete_config_file)
        
        print(f"\nConfiguration pull completed!")
        print(f"Data saved to: {output_dir}")
        print(f"Complete config saved to: {complete_config_file}")
        
        return self.config_data
    
    def _save_json(self, data: Dict, filepath: str) -> None:
        """Save data to JSON file with pretty formatting"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        print(f"Saved: {filepath}")


def load_config(config_file: str) -> Dict:
    """Load configuration from JSON file"""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Config file {config_file} not found!")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing config file: {e}")
        sys.exit(1)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Pull configuration from Firewalla Gold Pro')
    parser.add_argument('--config', help='Path to configuration file (JSON)')
    parser.add_argument('--token', help='Firewalla personal access token')
    parser.add_argument('--domain', help='Firewalla MSP domain')
    parser.add_argument('--box-id', help='Specific box ID to pull config for')
    parser.add_argument('--output-dir', default='firewalla_config', 
                       help='Output directory for configuration files')
    
    args = parser.parse_args()
    
    # Get configuration
    if args.config:
        config = load_config(args.config)
        domain = config.get('domain')
        token = config.get('token')
    else:
        domain = args.domain
        token = args.token
    
    if not domain or not token:
        print("Error: Both domain and token are required!")
        print("Use --config file or provide --domain and --token arguments")
        sys.exit(1)
    
    try:
        # Create API client
        client = FirewallaAPIClient(domain, token)
        
        # Create config puller
        puller = FirewallaConfigPuller(client)
        
        # Pull configuration
        config_data = puller.pull_all_config(args.box_id, args.output_dir)
        
        # Print summary
        print(f"\nSummary:")
        print(f"- Total boxes: {len(config_data.get('boxes', []))}")
        for box in config_data.get('boxes', []):
            box_gid = box.get('gid')
            if box_gid in config_data:
                box_config = config_data[box_gid]
                print(f"  - {box.get('name', 'Unknown')}: {len(box_config.get('devices', []))} devices, "
                      f"{len(box_config.get('flows', []))} flows, {len(box_config.get('alarms', []))} alarms")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
