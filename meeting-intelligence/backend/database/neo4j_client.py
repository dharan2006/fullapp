from neo4j import GraphDatabase
from backend.core.config import settings
from backend.utils.logger import logger

class Neo4jClient:
    def __init__(self):
        self.driver = None
        if settings.NEO4J_ENABLED:
            try:
                self.driver = GraphDatabase.driver(
                    settings.NEO4J_URI, 
                    auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
                )
                logger.info("✅ Neo4j connected successfully")
            except Exception as e:
                logger.error(f"❌ Neo4j connection failed: {e}")

    def close(self):
        if self.driver:
            self.driver.close()

    def query(self, query: str, parameters: dict = None):
        if not self.driver:
            logger.warning("⚠️ Neo4j driver not initialized")
            return None
            
        with self.driver.session() as session:
            try:
                result = session.run(query, parameters)
                return [record for record in result]
            except Exception as e:
                logger.error(f"❌ Query failed: {query}\nError: {e}")
                raise

neo4j_client = Neo4jClient()
