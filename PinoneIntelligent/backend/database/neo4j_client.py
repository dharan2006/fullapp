from neo4j import GraphDatabase
import logging
from contextlib import contextmanager
from typing import Generator

logger = logging.getLogger(__name__)

class Neo4jClient:
    """Neo4j database client with connection pooling"""
    
    def __init__(
        self, 
        uri: str = "bolt://localhost:7687",
        user: str = "neo4j",
        password: str = "password"
    ):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        logger.info(f"Connected to Neo4j at {uri}")
    
    @contextmanager
    def session(self) -> Generator:
        """Context manager for Neo4j sessions"""
        session = self.driver.session()
        try:
            yield session
        finally:
            session.close()
    
    def close(self):
        """Close driver connection"""
        self.driver.close()
    
    def verify_connectivity(self):
        """Test connection"""
        try:
            with self.session() as session:
                result = session.run("RETURN 1 as num")
                record = result.single()
                if record and record["num"] == 1:
                    logger.info("Neo4j connectivity verified")
                    return True
        except Exception as e:
            logger.error(f"Neo4j connection failed: {e}")
            return False
        return False
