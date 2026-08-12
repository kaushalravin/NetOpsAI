from typing import List, Dict, Any, Optional
from bson import ObjectId
from datetime import datetime, timedelta
from app.database.mongodb import db_client
from app.models.flow import serialize_mongo_doc

class FlowRepository:
    def __init__(self):
        # The collection might be None initially before db_client.connect()
        pass

    @property
    def collection(self):
        return db_client.logs_collection

    def insert(self, flow_data: Dict[str, Any]) -> str:
        if self.collection is None:
            raise ConnectionError("MongoDB is not connected")
        # Ensure timestamp is set
        if "timestamp" not in flow_data:
            flow_data["timestamp"] = datetime.utcnow().isoformat() + "Z"
        result = self.collection.insert_one(flow_data)
        return str(result.inserted_id)

    def get_by_id(self, flow_id: str) -> Optional[Dict[str, Any]]:
        if self.collection is None:
            raise ConnectionError("MongoDB is not connected")
        try:
            doc = self.collection.find_one({"_id": ObjectId(flow_id)})
            return serialize_mongo_doc(doc) if doc else None
        except Exception:
            return None

    def get_recent(
        self,
        limit: int = 50,
        skip: int = 0,
        protocol: Optional[str] = None,
        source_ip: Optional[str] = None,
        destination_ip: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        if self.collection is None:
            raise ConnectionError("MongoDB is not connected")
        
        query: Dict[str, Any] = {}
        if protocol:
            query["protocol"] = protocol.upper()
        if source_ip:
            query["source_ip"] = source_ip
        if destination_ip:
            query["destination_ip"] = destination_ip

        cursor = self.collection.find(query).sort("timestamp", -1).skip(skip).limit(limit)
        return [serialize_mongo_doc(doc) for doc in cursor]

    def count(
        self,
        protocol: Optional[str] = None,
        source_ip: Optional[str] = None,
        destination_ip: Optional[str] = None
    ) -> int:
        if self.collection is None:
            raise ConnectionError("MongoDB is not connected")
        
        query: Dict[str, Any] = {}
        if protocol:
            query["protocol"] = protocol.upper()
        if source_ip:
            query["source_ip"] = source_ip
        if destination_ip:
            query["destination_ip"] = destination_ip

        return self.collection.count_documents(query)

    def get_current_stats(self) -> Dict[str, Any]:
        """Calculates current statistics. Returns mock/default if collection is empty."""
        if self.collection is None:
            raise ConnectionError("MongoDB is not connected")
        
        # Let's count totals
        total_docs = self.collection.count_documents({})
        if total_docs == 0:
            # Return healthy defaults
            return {
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "packets_per_second": 0.0,
                "bytes_per_second": 0.0,
                "active_flows": 0,
                "tcp_packets": 0,
                "udp_packets": 0,
                "icmp_packets": 0,
                "unique_source_ips": 0,
                "unique_destination_ips": 0
            }

        # Query unique IPs
        unique_src = len(self.collection.distinct("source_ip"))
        unique_dst = len(self.collection.distinct("destination_ip"))

        # Query protocol distribution
        pipeline = [
            {"$group": {
                "_id": "$protocol",
                "count": {"$sum": 1},
                "total_forward_packets": {"$sum": "$total_forward_packets"},
                "total_backward_packets": {"$sum": "$total_backward_packets"},
                "total_length_forward_packets": {"$sum": "$total_length_forward_packets"},
                "total_length_backward_packets": {"$sum": "$total_length_backward_packets"}
            }}
        ]
        results = list(self.collection.aggregate(pipeline))
        
        tcp_p = 0
        udp_p = 0
        icmp_p = 0
        total_packets = 0
        total_bytes = 0

        for res in results:
            proto = str(res["_id"]).upper()
            pkts = int(res["total_forward_packets"] + res["total_backward_packets"])
            bytes_val = float(res["total_length_forward_packets"] + res["total_length_backward_packets"])
            total_packets += pkts
            total_bytes += bytes_val

            if proto == "TCP":
                tcp_p = pkts
            elif proto == "UDP":
                udp_p = pkts
            elif proto == "ICMP":
                icmp_p = pkts

        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "packets_per_second": round(total_packets / max(total_docs, 1), 2),
            "bytes_per_second": round(total_bytes / max(total_docs, 1), 2),
            "active_flows": total_docs,
            "tcp_packets": tcp_p,
            "udp_packets": udp_p,
            "icmp_packets": icmp_p,
            "unique_source_ips": unique_src,
            "unique_destination_ips": unique_dst
        }

    def get_traffic_history(self, duration_str: str) -> List[Dict[str, Any]]:
        if self.collection is None:
            raise ConnectionError("MongoDB is not connected")
        
        # Parse duration
        now = datetime.utcnow()
        if duration_str == "5m":
            delta = timedelta(minutes=5)
        elif duration_str == "15m":
            delta = timedelta(minutes=15)
        elif duration_str == "1h":
            delta = timedelta(hours=1)
        elif duration_str == "6h":
            delta = timedelta(hours=6)
        elif duration_str == "24h":
            delta = timedelta(hours=24)
        else:
            delta = timedelta(hours=1)

        start_time = now - delta
        start_time_iso = start_time.isoformat() + "Z"

        # Match recent logs
        pipeline = [
            {"$match": {"timestamp": {"$gte": start_time_iso}}},
            {"$project": {
                "timestamp": 1,
                "total_pkts": {"$add": ["$total_forward_packets", "$total_backward_packets"]},
                "total_bytes": {"$add": ["$total_length_forward_packets", "$total_length_backward_packets"]}
            }}
        ]
        
        docs = list(self.collection.aggregate(pipeline))
        # Group into 1-minute intervals for simplicity
        # Format timestamp to HH:MM
        history: Dict[str, Dict[str, Any]] = {}
        for d in docs:
            # Parse timestamp
            ts_str = d["timestamp"]
            try:
                # e.g. 2026-08-11T14:32:25Z
                dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                minute_key = dt.strftime("%H:%M")
            except Exception:
                minute_key = now.strftime("%H:%M")
            
            if minute_key not in history:
                history[minute_key] = {"packets_per_second": 0.0, "bytes_per_second": 0.0, "count": 0}
            
            history[minute_key]["packets_per_second"] += d.get("total_pkts", 0)
            history[minute_key]["bytes_per_second"] += d.get("total_bytes", 0)
            history[minute_key]["count"] += 1

        result = []
        for k, v in sorted(history.items()):
            count = max(v["count"], 1)
            result.append({
                "timestamp": k,
                "packets_per_second": round(v["packets_per_second"] / count, 2),
                "bytes_per_second": round(v["bytes_per_second"] / count, 2)
            })

        # Return a couple of mock points if empty, just so client gets valid structure
        if not result:
            for i in range(5):
                t = now - timedelta(minutes=5-i)
                result.append({
                    "timestamp": t.strftime("%H:%M"),
                    "packets_per_second": 0.0,
                    "bytes_per_second": 0.0
                })

        return result

    def get_protocol_distribution(self) -> Dict[str, float]:
        if self.collection is None:
            raise ConnectionError("MongoDB is not connected")
        
        total_docs = self.collection.count_documents({})
        if total_docs == 0:
            return {"TCP": 0.0, "UDP": 0.0, "ICMP": 0.0}

        pipeline = [
            {"$group": {
                "_id": "$protocol",
                "count": {"$sum": 1}
            }}
        ]
        results = list(self.collection.aggregate(pipeline))
        
        dist = {}
        for r in results:
            proto = str(r["_id"]).upper()
            dist[proto] = round((r["count"] / total_docs) * 100, 2)
            
        # Ensure TCP, UDP, ICMP are present
        for p in ["TCP", "UDP", "ICMP"]:
            if p not in dist:
                dist[p] = 0.0
        return dist

    def get_top_sources(self, limit: int = 10) -> List[Dict[str, Any]]:
        if self.collection is None:
            raise ConnectionError("MongoDB is not connected")
            
        pipeline = [
            {"$group": {
                "_id": "$source_ip",
                "packet_count": {"$sum": {"$add": ["$total_forward_packets", "$total_backward_packets"]}},
                "bytes": {"$sum": {"$add": ["$total_length_forward_packets", "$total_length_backward_packets"]}}
            }},
            {"$sort": {"packet_count": -1}},
            {"$limit": limit},
            {"$project": {
                "_id": 0,
                "ip": "$_id",
                "packet_count": 1,
                "bytes": 1
            }}
        ]
        
        return list(self.collection.aggregate(pipeline))

flow_repository = FlowRepository()
