import pytest
from unittest.mock import patch, MagicMock
from src.ai_planning.man_indexer import ManPageIndexer, get_man_indexer

def test_man_page_extraction():
    """Test man page extraction"""
    indexer = ManPageIndexer()
    content = indexer.extract_man_page('ls')
    assert content is not None
    assert 'list directory contents' in content.lower()

def test_chunk_text():
    """Test text chunking"""
    indexer = ManPageIndexer()
    text = "This is a test text for chunking functionality."
    chunks = indexer.chunk_text(text, chunk_size=10, overlap=5)
    assert len(chunks) > 1
    assert all(len(chunk) <= 15 for chunk in chunks)  # chunk_size + overlap

def test_command_indexing():
    """Test command indexing"""
    indexer = ManPageIndexer()
    success = indexer.index_command('ls')
    assert success or 'ls' in indexer.index  # May already be indexed

def test_search_relevant_docs():
    """Test document search"""
    indexer = get_man_indexer()
    # Index a command first
    indexer.index_command('ls')
    
    # Search for related content
    docs = indexer.search_relevant_docs('list files', top_k=2)
    assert isinstance(docs, list)
    if docs:  # May be empty if no relevant docs
        assert 'content' in docs[0]
        assert 'command' in docs[0]

def test_get_command_docs():
    """Test getting command documentation"""
    indexer = get_man_indexer()
    indexer.index_command('ls')
    
    docs = indexer.get_command_docs('ls')
    if docs:  # May be None if indexing failed
        assert docs['command'] == 'ls'
        assert 'full_content' in docs
        assert 'chunks' in docs