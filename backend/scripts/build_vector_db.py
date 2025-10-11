import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
import uuid
import ast
from app.services import get_vector_store
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def join_product_info(row):
    """Join product information into a single searchable string"""
    title = row.get('title', '') or ''
    product_promotion = row.get('product_promotion', '') or ''
    product_specs = row.get('product_specs', '') or ''
    current_price = row.get('current_price', '') or ''
    color_options = row.get('color_options', '') or ''
    
    final_string = ""
    
    if title:
        final_string += f"{title}"
    
    if product_promotion:
        product_promotion = str(product_promotion).replace("<br>", " ").replace("\n", " ")
        final_string += f" {product_promotion}"
    
    if product_specs:
        product_specs = str(product_specs).replace("<br>", " ").replace("\n", " ")
        final_string += f" {product_specs}"
    
    if current_price:
        final_string += f" có giá: {current_price}"
    
    if color_options:
        final_string += " có màu sắc: "
        try:
            if isinstance(color_options, str) and color_options.startswith('['):
                colors = ast.literal_eval(color_options)
                final_string += ", ".join(colors)
            else:
                final_string += str(color_options)
        except:
            final_string += str(color_options)
    
    return final_string


def main():
    """Main function to build vector database"""
    logger.info("Starting vector database build...")
    
    # Check if CSV file exists
    csv_path = "./data/raw/hoanghamobile.csv"
    if not os.path.exists(csv_path):
        logger.error(f"CSV file not found: {csv_path}")
        logger.info("Please place your CSV file at: ./data/raw/hoanghamobile.csv")
        return
    
    try:
        # Load CSV
        logger.info(f"Loading CSV from {csv_path}")
        df = pd.read_csv(csv_path)
        logger.info(f"Loaded {len(df)} records")
        
        # Create information column
        logger.info("Processing product information...")
        df['information'] = df.apply(join_product_info, axis=1)
        
        # Filter out empty information
        df = df[df['information'].notna() & (df['information'].str.len() > 10)]
        logger.info(f"Filtered to {len(df)} valid records")
        
        # Prepare documents and metadata
        documents = []
        metadatas = []
        ids = []
        
        for idx, row in df.iterrows():
            # Document text
            documents.append(row['information'])
            
            # Metadata
            metadata = {
                "title": str(row.get("title", ""))[:500],
                "current_price": str(row.get("current_price", ""))[:100],
                "product_specs": str(row.get("product_specs", ""))[:500],
                "product_promotion": str(row.get("product_promotion", ""))[:500],
                "color_options": str(row.get("color_options", ""))[:200]
            }
            metadatas.append(metadata)
            
            # Unique ID
            ids.append(str(uuid.uuid4()))
        
        # Get vector store
        logger.info("Initializing vector store...")
        vector_store = get_vector_store()
        
        # Delete existing collection if it exists
        try:
            vector_store.delete_collection()
            vector_store._init_collection()
            logger.info("Existing collection deleted and recreated")
        except:
            pass
        
        # Add documents in batches
        logger.info("Adding documents to vector store...")
        vector_store.add_documents_batch(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
            batch_size=128
        )
        
        # Verify
        count = vector_store.get_collection_count()
        logger.info(f"✅ Successfully built vector database!")
        logger.info(f"   Total documents: {count}")
        logger.info(f"   Database location: {settings.VECTOR_DB_PATH}")
        
        # Test search
        logger.info("\nTesting vector search...")
        test_query = "Nokia 3210"
        results = vector_store.search(test_query, n_results=2)
        
        if results:
            logger.info(f"Test query '{test_query}' returned {len(results)} results")
            logger.info("Sample result:")
            logger.info(f"  Title: {results[0]['metadata'].get('title', 'N/A')}")
            logger.info(f"  Price: {results[0]['metadata'].get('current_price', 'N/A')}")
        else:
            logger.warning("Test query returned no results")
        
        logger.info("\n✅ Vector database build completed successfully!")
        
    except Exception as e:
        logger.error(f"Error building vector database: {e}", exc_info=True)
        return


if __name__ == "__main__":
    main()