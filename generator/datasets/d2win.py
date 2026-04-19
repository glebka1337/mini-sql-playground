import random
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List

from .base import BaseDatasetGenerator


class D2WinDataset(BaseDatasetGenerator):
    """
    Dataset generator for D2Win streamer donation platform.
    
    Generates realistic donation platform data including streamers, users 
    with different behavioral profiles, and time-series donation events.
    """

    def get_tables_schema(self) -> Dict[str, str]:
        """Returns the DDL for the tables."""
        return {
            "streamers": "(id UUID, username String, category String, is_top UInt8) ENGINE = MergeTree ORDER BY id",
            "users": "(id UUID, username String, acquisition_source String, profile_type String) ENGINE = MergeTree ORDER BY id",
            "donations": "(id UUID, streamer_id UUID, user_id UUID, amount Float32, currency String, message String, created_at DateTime) ENGINE = MergeTree ORDER BY (streamer_id, created_at)"
        }

    def generate_insert_data(self, force: bool = False) -> None:
        """
        Generates and inserts data in batches.
        
        Args:
            force (bool): If True, ignores checking if data already exists.
        """
        if not force and self.check_data_exists():
            print("Data already exists. Skipping D2Win generation.")
            return

        # 1. Generate Streamers
        streamers = self._generate_streamers()
        self.client.insert(f"{self.db}.streamers", streamers, column_names=["id", "username", "category", "is_top"])

        # 2. Generate Users
        users = self._generate_users()
        self.client.insert(f"{self.db}.users", users, column_names=["id", "username", "acquisition_source", "profile_type"])

        # 3. Generate Donations
        self._generate_and_insert_donations(streamers, users)

    def _generate_streamers(self) -> List[List[Any]]:
        """Generates 20 streamers according to specifications."""
        categories = ['gaming', 'irl', 'music']
        streamers = []
        for i in range(20):
            s_id = uuid.uuid4()
            if i == 0:  # Index 0 is reserved for the anomaly streamer
                username = 'scam_master_3000'
                category = random.choice(categories)
                is_top = 0
            else:
                username = self.fake.user_name()
                category = random.choice(categories)
                # Ensure exactly 3 streamers are top streamers
                is_top = 1 if 1 <= i <= 3 else 0
                
            streamers.append([s_id, username, category, is_top])
        return streamers

    def _generate_users(self) -> List[List[Any]]:
        """Generates 5000 users with different source and profile constraints."""
        sources = ['tiktok', 'youtube', 'direct']
        source_weights = [0.5, 0.3, 0.2]
        
        profiles = ['whale', 'active', 'one_time']
        profile_weights = [0.05, 0.20, 0.75]
        
        users = []
        for _ in range(5000):
            u_id = uuid.uuid4()
            username = self.fake.user_name()
            source = random.choices(sources, weights=source_weights, k=1)[0]
            profile = random.choices(profiles, weights=profile_weights, k=1)[0]
            users.append([u_id, username, source, profile])
        return users

    def _generate_and_insert_donations(self, streamers: List[List[Any]], users: List[List[Any]]) -> None:
        """
        Generates 60 days of donations and inserts them in batches,
        handling peak hours and random bot attack anomalies.
        """
        profile_params = {
            'whale': {'freq': 0.8, 'min_avg': 500, 'max_avg': 5000},
            'active': {'freq': 0.3, 'min_avg': 50, 'max_avg': 200},
            'one_time': {'freq': 0.05, 'min_avg': 5, 'max_avg': 50},
        }
        
        # Precompute user expected amounts and frequencies
        user_data = []
        for u in users:
            p = profile_params[u[3]]  # target profile_type
            avg_amount = random.uniform(p['min_avg'], p['max_avg'])
            user_data.append({
                'id': u[0],
                'freq': p['freq'],
                'avg_amount': avg_amount
            })
            
        streamer_ids = [s[0] for s in streamers]
        streamer_weights = [10 if s[3] else 1 for s in streamers]  # s[3] is is_top flag
        scam_streamer_id = next(s[0] for s in streamers if s[1] == 'scam_master_3000')

        # Time pattern probabilities (hours 19-22 have 5x weight)
        hours = list(range(24))
        hour_weights = [5 if 19 <= h <= 22 else 1 for h in hours]
        
        start_date = datetime.now() - timedelta(days=60)
        batch = []
        batch_size = 10000
        
        for day in range(60):
            current_date = start_date + timedelta(days=day)
            
            # 1. Anomaly: 2% chance of bot attack per day
            if random.random() < 0.02:
                num_bots = random.randint(5, 20)
                for _ in range(num_bots):
                    bot_id = uuid.uuid4()
                    attack_hour = random.choices(hours, weights=hour_weights, k=1)[0]
                    attack_time = current_date.replace(
                        hour=attack_hour, minute=random.randint(0, 59), second=random.randint(0, 59)
                    )
                    batch.append([
                        uuid.uuid4(),           
                        scam_streamer_id,      
                        bot_id,                
                        round(random.uniform(0.1, 2.0), 2), 
                        'UAH',
                        self.fake.sentence(nb_words=3),  
                        attack_time            
                    ])

            # 2. Daily simulation for regular users
            for u in user_data:
                if random.random() < u['freq']:
                    target_streamer_id = random.choices(streamer_ids, weights=streamer_weights, k=1)[0]
                    
                    # Amount varies roughly +/- 20% around average
                    amount = u['avg_amount'] * random.uniform(0.8, 1.2)
                    
                    h = random.choices(hours, weights=hour_weights, k=1)[0]
                    created_at = current_date.replace(
                        hour=h, minute=random.randint(0, 59), second=random.randint(0, 59)
                    )
                    
                    # Message occasionally empty
                    msg = self.fake.sentence() if random.random() < 0.8 else ""
                    
                    batch.append([
                        uuid.uuid4(),
                        target_streamer_id,
                        u['id'],
                        round(amount, 2),
                        'UAH',
                        msg,
                        created_at
                    ])
                    
            if len(batch) >= batch_size:
                self.client.insert(
                    f"{self.db}.donations", 
                    batch, 
                    column_names=["id", "streamer_id", "user_id", "amount", "currency", "message", "created_at"]
                )
                batch.clear()

        # Insert any remaining rows in the last day(s) that didn't hit batch_size
        if batch:
            self.client.insert(
                f"{self.db}.donations", 
                batch, 
                column_names=["id", "streamer_id", "user_id", "amount", "currency", "message", "created_at"]
            )
