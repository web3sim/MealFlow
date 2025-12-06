"""Local encrypted storage for recipes and inventory."""
import os
import json
from pathlib import Path
from cryptography.fernet import Fernet


class EncryptedStorage:
    """Handles encrypted local storage."""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.key_file = self.data_dir / '.key'
        self.key = self._load_or_create_key()
        self.cipher = Fernet(self.key)
    
    def _load_or_create_key(self) -> bytes:
        """Load existing encryption key or create new one."""
        if self.key_file.exists():
            with open(self.key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
            # Secure the key file
            os.chmod(self.key_file, 0o600)
            return key
    
    def write(self, name: str, data: str):
        """Write encrypted data to file."""
        encrypted = self.cipher.encrypt(data.encode())
        file_path = self.data_dir / f'{name}.enc'
        with open(file_path, 'wb') as f:
            f.write(encrypted)
    
    def read(self, name: str) -> str:
        """Read and decrypt data from file."""
        file_path = self.data_dir / f'{name}.enc'
        if not file_path.exists():
            return None
        
        with open(file_path, 'rb') as f:
            encrypted = f.read()
        
        decrypted = self.cipher.decrypt(encrypted)
        return decrypted.decode()
    
    def delete(self, name: str):
        """Delete encrypted file."""
        file_path = self.data_dir / f'{name}.enc'
        if file_path.exists():
            file_path.unlink()
    
    def list_files(self) -> list:
        """List all encrypted files."""
        return [f.stem for f in self.data_dir.glob('*.enc')]
