import pandas as pd
import logging
from createMySQLEngine import createSQLengine


class AtliqSalesETL:
    def __init__(self, logFile = 'atliqEtl.Log'):
        """Initialize database connection and logging configuration"""
        self.engine = createSQLengine() # Change host details on createMySQLEngine
        if not self.engine:
            raise ConnectionError("Could not connect to database.")
        
        # Configure logging
        logging.basicConfig(
            filename= logFile,
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt ='%Y-%m-%d %H:%M:%S'
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info("ETL Pipeline Starting")
        
    def extract(self):
        """Extracts raw data from MySQL database"""
        try:
            self.logger.info("Extraction started.")
            self.customers = pd.read_sql("SELECT * FROM customers", con=self.engine)
            self.markets = pd.read_sql("SELECT * FROM markets", con=self.engine)
            self.products = pd.read_sql("SELECT * FROM products", con=self.engine)
            self.transactions = pd.read_sql("SELECT * FROM transactions", con=self.engine)
            
            self.logger.info(f"Extraction successful. Retrieved {len(self.transactions)} transactions.")
            return True
        except Exception as e:
            self.logger.error(f"Extraction failed: {e}")
            return False
    
    def transform(self, USD_TO_INR=75):
        """Performs data cleaning, normalization and validation"""
        try:
            self.logger.info("Transformation started.")
            df = self.transactions.copy()

            # 1. Currency Normalization (USD to INR)
            mask_usd = df['currency'].isin(['USD', 'USD\r'])
            df.loc[mask_usd, 'sales_amount'] = df['sales_amount'] * USD_TO_INR
            df['currency'] = 'INR'
            
            # 2. Cleaning: Remove non-positive sales and out-of-scope markets
            df = df[df['sales_amount'] > 0]
            df = df[~df['market_code'].isin(['Mark097', 'Mark999'])]

            # 3. Denormalization (Merging tables)
            master_df = df.merge(self.customers, on='customer_code', how='left')
            master_df = master_df.merge(self.markets, left_on='market_code', right_on='markets_code', how='left')
            self.processed_data = master_df.merge(self.products, on='product_code', how='left')
            
            self.logger.info("Transformation and validation successful.")
            return True
        except Exception as e:
            self.logger.error(f"Transformation failed: {e}")
            return False
    
    def load(self, tableName = 'salesCleaned'):
        """Loads the cleaned master table back into MySQL."""
        try:
            self.logger.info(f"Loading data into table: {tableName}")
            # Force replace the new table if already exists
            self.processed_data.to_sql(tableName, con=self.engine, if_exists='replace', index=False)
            self.logger.info("Load successful.")
            return True
        except Exception as e:
            self.logger.error(f"Load failed: {e}")
            return False
        
    def runFullPipeline(self):
        """Orchestrates the E, T, and L methods in order."""
        self.logger.info("--- Starting Full Pipeline Execution ---")
        if self.extract():
            if self.transform():
                if self.load():
                    self.logger.info("--- Pipeline Completed Successfully ---")
                    self.logger.info("Pipeline executed successfully. See log for details.")
                    return
        self.logger.info("Pipeline failed. Check atliqEtl.log for errors.")


if __name__ == "__main__":
    etl = AtliqSalesETL()
    try:
        etl.runFullPipeline()
    finally:
        # Close database connection after use
        etl.engine.dispose()