# Firewalla Gold Pro Configuration Puller

This tool allows you to connect to your Firewalla Gold Pro via the MSP API and retrieve comprehensive configuration data including device information, network flows, alarms, and network configuration.

## Features

- **Complete Configuration Export**: Pull all configuration data from your Firewalla Gold Pro
- **Multiple Data Types**: Retrieve devices, network flows, alarms, and network configuration
- **Organized Output**: Save data in structured JSON files with timestamps
- **Error Handling**: Robust error handling with retry mechanisms
- **Flexible Usage**: Support for both config files and command-line arguments

## Prerequisites

1. **Firewalla MSP Account**: You need a Firewalla account with MSP access
2. **Personal Access Token**: Generate a personal access token from your Firewalla account
3. **Python 3.7+**: Ensure you have Python 3.7 or higher installed

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get Your Firewalla API Credentials

1. Log in to your Firewalla account
2. Navigate to Account Settings
3. Click on "Create New Token"
4. Provide a descriptive name for the token
5. Copy the generated token (you won't be able to see it again)

### 3. Configure the Tool

Create a configuration file by copying the example:

```bash
cp config.json.example config.json
```

Edit `config.json` with your credentials:

```json
{
  "domain": "api.firewalla.com",
  "token": "your_actual_personal_access_token_here"
}
```

**Note**: Replace `api.firewalla.com` with your actual Firewalla MSP domain if different.

## Usage

### Basic Usage (Using Config File)

```bash
python firewalla_config_puller.py --config config.json
```

### Command Line Arguments

```bash
python firewalla_config_puller.py --token YOUR_TOKEN --domain YOUR_DOMAIN
```

### Pull Configuration for Specific Box

```bash
python firewalla_config_puller.py --config config.json --box-id YOUR_BOX_ID
```

### Custom Output Directory

```bash
python firewalla_config_puller.py --config config.json --output-dir my_firewalla_backup
```

## Output Structure

The tool creates the following files in the output directory:

```
firewalla_config/
├── boxes.json                           # All Firewalla boxes
├── complete_config_20250101_120000.json # Complete configuration with timestamp
├── box_name_devices.json                # Devices for each box
├── box_name_flows.json                  # Network flows for each box
├── box_name_alarms.json                 # Alarms for each box
└── box_name_network.json                # Network configuration for each box
```

## Data Retrieved

### Box Information
- Box GID, name, model, mode, version
- Connection status and last seen information
- Network interfaces and IP addresses

### Device Information
- Connected devices with MAC addresses
- IP addresses and hostnames
- Device types and manufacturers
- Network segment information

### Network Flows
- Source and destination IPs/ports
- Protocol information
- Flow statistics and timestamps
- Application and service identification

### Alarms
- Security alerts and notifications
- Alarm types and severity levels
- Timestamps and affected devices
- Resolution status

### Network Configuration
- Network interfaces and VLANs
- Routing information
- DNS settings
- Firewall rules (if accessible)

## API Endpoints Used

The tool utilizes the following Firewalla MSP API endpoints:

- `GET /v2/boxes` - List all Firewalla boxes
- `GET /v2/devices?box={box_id}` - Get devices for a specific box
- `GET /v2/flows?box={box_id}` - Get network flows for a specific box
- `GET /v2/alarms?box={box_id}` - Get alarms for a specific box
- `GET /v2/boxes/{box_id}/network` - Get network configuration for a specific box

## Error Handling

The tool includes comprehensive error handling:

- **Retry Logic**: Automatic retry for failed requests with exponential backoff
- **Timeout Handling**: 30-second timeout for API requests
- **Graceful Degradation**: Continues processing other boxes if one fails
- **Detailed Logging**: Clear error messages and progress indicators

## Security Considerations

- **Token Security**: Keep your personal access token secure and never commit it to version control
- **Network Security**: All API communications use HTTPS
- **Data Privacy**: Configuration data may contain sensitive network information

## Troubleshooting

### Common Issues

1. **Authentication Errors**
   - Verify your personal access token is correct
   - Ensure your Firewalla account has MSP access
   - Check that the domain is correct

2. **Network Connectivity**
   - Ensure you can reach the Firewalla API endpoints
   - Check firewall rules if running behind a corporate firewall

3. **Permission Errors**
   - Some endpoints may require specific permissions
   - Contact Firewalla support if you encounter permission issues

### Getting Help

- **Firewalla Documentation**: [docs.firewalla.net](https://docs.firewalla.net/)
- **Firewalla Support**: [help.firewalla.com](https://help.firewalla.com/)
- **Community Forums**: [Firewalla Community](https://help.firewalla.com/hc/en-us/community/topics)

## Example Output

After running the tool, you'll see output like:

```
Starting Firewalla configuration pull...
Fetching Firewalla boxes...
Saved: firewalla_config/boxes.json

Processing box: My Firewalla Gold Pro (abc123)
Fetching devices for box abc123...
Saved: firewalla_config/My Firewalla Gold Pro_devices.json
Fetching network flows for box abc123...
Saved: firewalla_config/My Firewalla Gold Pro_flows.json
Fetching alarms for box abc123...
Saved: firewalla_config/My Firewalla Gold Pro_alarms.json
Fetching network configuration for box abc123...
Saved: firewalla_config/My Firewalla Gold Pro_network.json

Configuration pull completed!
Data saved to: firewalla_config
Complete config saved to: firewalla_config/complete_config_20250101_120000.json

Summary:
- Total boxes: 1
  - My Firewalla Gold Pro: 15 devices, 1000 flows, 3 alarms
```

## License

This tool is provided as-is for educational and administrative purposes. Please ensure compliance with Firewalla's terms of service when using their API.
