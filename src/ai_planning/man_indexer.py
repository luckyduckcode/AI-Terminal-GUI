# Man Page Indexer and RAG System

import os
import json
import subprocess
import hashlib
from typing import List, Dict, Optional
import pickle

class ManPageIndexer:
    """Index man pages for RAG-based command assistance"""

    def __init__(self, cache_dir: str = "~/.ai-terminal/man_cache"):
        self.cache_dir = os.path.expanduser(cache_dir)
        os.makedirs(self.cache_dir, exist_ok=True)
        self.index_file = os.path.join(self.cache_dir, "man_index.pkl")
        self.docs_file = os.path.join(self.cache_dir, "man_docs.pkl")
        self.index = {}
        self.documents = []
        self.load_cache()

    def load_cache(self):
        """Load cached index and documents"""
        try:
            if os.path.exists(self.index_file):
                with open(self.index_file, 'rb') as f:
                    self.index = pickle.load(f)
            if os.path.exists(self.docs_file):
                with open(self.docs_file, 'rb') as f:
                    self.documents = pickle.load(f)
        except Exception as e:
            print(f"Warning: Could not load cache: {e}")
            self.index = {}
            self.documents = []

    def save_cache(self):
        """Save index and documents to cache"""
        try:
            with open(self.index_file, 'wb') as f:
                pickle.dump(self.index, f)
            with open(self.docs_file, 'wb') as f:
                pickle.dump(self.documents, f)
        except Exception as e:
            print(f"Warning: Could not save cache: {e}")

    def extract_man_page(self, command: str) -> Optional[str]:
        """Extract man page content for a command"""
        try:
            # Try to get man page
            result = subprocess.run(['man', command],
                                  capture_output=True,
                                  text=True,
                                  timeout=10)
            if result.returncode == 0:
                return result.stdout
            else:
                # Try whatis for brief description
                result = subprocess.run(['whatis', command],
                                      capture_output=True,
                                      text=True,
                                      timeout=5)
                if result.returncode == 0:
                    return f"Command: {command}\n{result.stdout}"
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        return None

    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
            if start >= len(text):
                break
        return chunks

    def index_command(self, command: str) -> bool:
        """Index a single command's man page"""
        if command in self.index:
            return True  # Already indexed

        content = self.extract_man_page(command)
        if not content:
            return False

        # Create chunks
        chunks = self.chunk_text(content)

        # Add to documents with metadata
        doc_id = len(self.documents)
        for i, chunk in enumerate(chunks):
            self.documents.append({
                'id': f"{command}_{i}",
                'command': command,
                'content': chunk,
                'chunk_id': i,
                'hash': hashlib.md5(chunk.encode()).hexdigest()
            })

        # Update index
        self.index[command] = {
            'doc_ids': [f"{command}_{i}" for i in range(len(chunks))],
            'last_updated': content[:200]  # Store first 200 chars for quick comparison
        }

        return True

    def index_common_commands(self):
        """Index commonly used Linux commands"""
        common_commands = [
            'ls', 'cd', 'pwd', 'cp', 'mv', 'rm', 'mkdir', 'rmdir', 'touch',
            'cat', 'less', 'head', 'tail', 'grep', 'find', 'which', 'whereis',
            'ps', 'top', 'kill', 'killall', 'bg', 'fg', 'jobs',
            'chmod', 'chown', 'chgrp', 'umask',
            'df', 'du', 'free', 'uname', 'whoami', 'id', 'groups',
            'tar', 'gzip', 'gunzip', 'zip', 'unzip',
            'ssh', 'scp', 'rsync', 'wget', 'curl',
            'apt', 'apt-get', 'yum', 'dnf', 'pacman',
            'systemctl', 'service', 'cron', 'crontab',
            'vim', 'nano', 'emacs', 'sed', 'awk',
            'python', 'python3', 'pip', 'pip3',
            'git', 'make', 'gcc', 'g++'
        ]

        indexed = 0
        for cmd in common_commands:
            if self.index_command(cmd):
                indexed += 1
                print(f"Indexed: {cmd}")

        print(f"Successfully indexed {indexed}/{len(common_commands)} commands")
        self.save_cache()

    def search_relevant_docs(self, query: str, top_k: int = 3) -> List[Dict]:
        """Simple keyword-based search for relevant documentation"""
        query_lower = query.lower()
        query_words = set(query_lower.split())

        scored_docs = []
        for doc in self.documents:
            content_lower = doc['content'].lower()
            # Simple scoring based on word overlap
            matching_words = query_words.intersection(set(content_lower.split()))
            score = len(matching_words)

            # Boost score for command name matches
            if doc['command'].lower() in query_lower:
                score += 10

            if score > 0:
                scored_docs.append((score, doc))

        # Sort by score and return top_k
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [doc for score, doc in scored_docs[:top_k]]

    def get_command_docs(self, command: str) -> Optional[Dict]:
        """Get documentation for a specific command"""
        if command in self.index:
            docs = [doc for doc in self.documents
                   if doc['command'] == command]
            if docs:
                return {
                    'command': command,
                    'full_content': '\n'.join(doc['content'] for doc in docs),
                    'chunks': docs
                }
        return None

# Global indexer instance
_man_indexer = None

def get_man_indexer() -> ManPageIndexer:
    """Get or create the global man page indexer"""
    global _man_indexer
    if _man_indexer is None:
        _man_indexer = ManPageIndexer()
    return _man_indexer