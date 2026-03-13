"""Initialize vector store with runbooks and incidents"""

import json
import logging
from pathlib import Path
from retrieval.embeddings import embedding_client
from retrieval.vector_store import vector_store

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_runbooks():
    """Load runbooks from markdown files"""
    runbooks_dir = Path("data/runbooks")
    documents = []
    
    for runbook_file in runbooks_dir.glob("*.md"):
        with open(runbook_file, 'r') as f:
            content = f.read()
        
        # Extract title from first heading
        title = runbook_file.stem.replace('_', ' ').title()
        
        documents.append({
            "content": content,
            "source_type": "runbook",
            "metadata": {
                "title": title,
                "source_path": str(runbook_file),
                "filename": runbook_file.name
            }
        })
    
    logger.info(f"Loaded {len(documents)} runbooks")
    return documents

def load_incidents():
    """Load incidents from JSON file"""
    incidents_file = Path("data/incidents/incidents.json")
    
    with open(incidents_file, 'r') as f:
        incidents = json.load(f)
    
    documents = []
    for incident in incidents:
        # Create a text representation of the incident
        content = f"""
Incident: {incident['title']}
ID: {incident['id']}
Severity: {incident['severity']}
Status: {incident['status']}

Description: {incident['description']}

Affected Services: {', '.join(incident['affected_services'])}

Root Cause: {incident['root_cause']}

Mitigation Steps:
{chr(10).join(f'- {step}' for step in incident['mitigation_steps'])}

Lessons Learned:
{chr(10).join(f'- {lesson}' for lesson in incident['lessons_learned'])}

Tags: {', '.join(incident['tags'])}
"""
        
        documents.append({
            "content": content.strip(),
            "source_type": "incident",
            "metadata": {
                "title": incident['title'],
                "incident_id": incident['id'],
                "severity": incident['severity'],
                "tags": incident['tags'],
                "affected_services": incident['affected_services']
            }
        })
    
    logger.info(f"Loaded {len(documents)} incidents")
    return documents

def chunk_document(doc, chunk_size=800, overlap=100):
    """Split long documents into chunks"""
    content = doc['content']
    chunks = []
    
    # Simple chunking by character count
    # In production, use smarter chunking (by paragraph, semantic boundaries)
    start = 0
    while start < len(content):
        end = start + chunk_size
        chunk_text = content[start:end]
        
        chunks.append({
            **doc,
            "content": chunk_text,
            "metadata": {
                **doc['metadata'],
                "chunk_start": start,
                "chunk_end": end,
                "is_chunk": True
            }
        })
        
        start += (chunk_size - overlap)
    
    return chunks if chunks else [doc]

def initialize_vector_store():
    """Load all data and build vector store"""
    logger.info("Initializing vector store...")
    
    # Load documents
    runbooks = load_runbooks()
    incidents = load_incidents()
    all_documents = runbooks + incidents
    
    # Chunk long documents
    chunked_documents = []
    for doc in all_documents:
        if len(doc['content']) > 1000:
            chunked_documents.extend(chunk_document(doc))
        else:
            chunked_documents.append(doc)
    
    logger.info(f"Total documents after chunking: {len(chunked_documents)}")
    
    # Generate embeddings
    logger.info("Generating embeddings...")
    texts = [doc['content'] for doc in chunked_documents]
    embeddings = embedding_client.embed_texts(texts)
    
    # Add to vector store
    logger.info("Adding documents to vector store...")
    vector_store.add_documents(chunked_documents, embeddings)
    
    # Save to disk
    vector_store_path = "data/vector_store.json"
    vector_store.save(vector_store_path)
    logger.info(f"Vector store saved to {vector_store_path}")
    
    logger.info("Vector store initialization complete!")
    return len(chunked_documents)

if __name__ == "__main__":
    try:
        num_docs = initialize_vector_store()
        print(f"\n✓ Successfully initialized vector store with {num_docs} documents")
    except Exception as e:
        logger.error(f"Failed to initialize vector store: {e}")
        raise
