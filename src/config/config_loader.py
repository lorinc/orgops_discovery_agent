"""
Purpose: Load and validate configuration from config files.

Role: Central configuration management for the application.
      Loads config based on ENVIRONMENT variable.

Assumptions:
- ENVIRONMENT env var set to 'dev' or 'prod' (defaults to 'dev')
- Config files exist in config/ directory
- Environment variables referenced in config are set
"""

import os
import json
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


def load_config(env: str = None) -> Dict[str, Any]:
    """
    Load configuration from config file.
    
    Args:
        env: Environment name ('dev' or 'prod'). If None, uses ENVIRONMENT env var.
    
    Returns:
        Configuration dictionary
    
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config is invalid
    """
    # Load environment variables first
    load_dotenv()
    
    # Determine environment
    if env is None:
        env = os.getenv('ENVIRONMENT', 'dev')
    
    # Load config file
    config_path = Path(__file__).parent.parent.parent / 'config' / f'{env}_config.json'
    
    if not config_path.exists():
        raise FileNotFoundError(
            f"Config file not found: {config_path}\n"
            f"Available environments: dev, prod"
        )
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    # Validate required sections
    required_sections = ['llm', 'gcp']
    for section in required_sections:
        if section not in config:
            raise ValueError(f"Config missing required section: {section}")
    
    # Resolve environment variable references
    config = _resolve_env_vars(config)
    
    return config


def _resolve_env_vars(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Resolve environment variable references in config.
    
    For keys ending in '_env', replace with actual env var value.
    """
    resolved = {}
    
    for key, value in config.items():
        if isinstance(value, dict):
            resolved[key] = _resolve_env_vars(value)
        elif isinstance(value, str) and key.endswith('_env'):
            # This is an env var reference
            env_var_name = value
            env_value = os.getenv(env_var_name)
            if env_value is None:
                raise ValueError(
                    f"Environment variable not set: {env_var_name}\n"
                    f"Referenced by config key: {key}"
                )
            # Store both the reference and the resolved value
            resolved[key] = value
            resolved[key.replace('_env', '')] = env_value
        else:
            resolved[key] = value
    
    return resolved


def get_gcp_config(config: Dict[str, Any]) -> Dict[str, str]:
    """
    Extract GCP configuration.
    
    Returns:
        Dict with project_id, location, credentials
    """
    gcp = config.get('gcp', {})
    return {
        'project_id': gcp.get('project_id'),
        'location': gcp.get('location'),
        'credentials': gcp.get('credentials')
    }


def get_llm_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract LLM configuration.
    
    Returns:
        Dict with provider, model, temperature, max_tokens
    """
    return config.get('llm', {})


if __name__ == "__main__":
    """Test config loading."""
    print("Testing config loader...\n")
    
    for env in ['dev', 'prod']:
        print(f"Loading {env} config:")
        try:
            config = load_config(env)
            print(f"  ✅ Loaded successfully")
            print(f"  Environment: {config.get('environment')}")
            print(f"  LLM: {config['llm']['provider']}/{config['llm']['model']}")
            print(f"  GCP Project: {config['gcp'].get('project_id', 'NOT SET')}")
            print()
        except Exception as e:
            print(f"  ❌ Error: {e}\n")
