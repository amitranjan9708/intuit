"""
Producer-Consumer pattern with thread synchronization.
"""

import threading
import queue
import time
import random


class DataContainer:
    """Thread-safe container for data items"""
    
    def __init__(self, name, items=None):
        self.name = name
        self._items = list(items) if items else []
        self._lock = threading.Lock()

    
    def add(self, item):
        with self._lock:
            self._items.append(item)
    

    def pop(self):
        with self._lock:
            if self._items:
                return self._items.pop(0)
            return None


    
    def is_empty(self):
        with self._lock:
            return len(self._items) == 0
    
    def size(self):
        with self._lock:
            return len(self._items)

    
    def get_all(self):
        with self._lock:
            return list(self._items)
    
    def __repr__(self):
        return f"DataContainer({self.name}, items={len(self._items)})"


class Producer(threading.Thread):
    """Reads from source container, puts items into shared queue"""
    
    def __init__(self, source, shared_queue, done_event, delay_range=(0.01, 0.05)):
        super().__init__()
        self.source = source
        self.queue = shared_queue
        self.done_event = done_event
        self.delay_range = delay_range
        self.items_produced = 0
        self.daemon = True
    
    def run(self):
        print(f"[Producer] Started, reading from {self.source.name}")
        
        while True:
            item = self.source.pop()
            
            if item is None:
                break
            
            time.sleep(random.uniform(*self.delay_range))
            
            self.queue.put(item)
            self.items_produced += 1
            print(f"[Producer] Produced: {item} (queue size: {self.queue.qsize()})")
        
        self.done_event.set()
        print(f"[Producer] Finished. Total items produced: {self.items_produced}")


class Consumer(threading.Thread):
    """Takes items from queue, stores in destination container"""
    
    def __init__(self, destination, shared_queue, done_event, delay_range=(0.02, 0.08)):
        super().__init__()
        self.destination = destination
        self.queue = shared_queue

        self.done_event = done_event
        self.delay_range = delay_range
        self.items_consumed = 0

        self.daemon = True
    
    def run(self):
        print(f"[Consumer] Started, writing to {self.destination.name}")
        
        while True:
            try:
                item = self.queue.get(timeout=0.1)
                time.sleep(random.uniform(*self.delay_range))
                
                self.destination.add(item)
                self.items_consumed += 1

                print(f"[Consumer] Consumed: {item} (remaining: {self.queue.qsize()})")
                self.queue.task_done()
                
            except queue.Empty:

                if self.done_event.is_set() and self.queue.empty():
                    break
        

        print(f"[Consumer] Finished. Total items consumed: {self.items_consumed}")


class ProducerConsumerPipeline:

    """Orchestrates the producer-consumer workflow"""
    
    def __init__(self, source_data, queue_size=10):
        self.source = DataContainer("Source", source_data)

        self.destination = DataContainer("Destination")

        self.shared_queue = queue.Queue(maxsize=queue_size)
        self.done_event = threading.Event()
        
        self.producer = None
        self.consumer = None
    
    def run(self):
        print("=" * 50)


        print("Starting Producer-Consumer Pipeline")
        print(f"Source items: {self.source.size()}")

        print("=" * 50)
        
        self.producer = Producer(self.source, self.shared_queue, self.done_event)
        self.consumer = Consumer(self.destination, self.shared_queue, self.done_event)
        
        start_time = time.time()
        
        self.producer.start()
        self.consumer.start()
        
        self.producer.join()
        self.consumer.join()
        
        elapsed = time.time() - start_time
        
        print("=" * 50)
        print("Pipeline Complete")
        print(f"Time elapsed: {elapsed:.3f}s")
        print(f"Items transferred: {self.consumer.items_consumed}")
        print("=" * 50)
        
        return self.get_results()
    
    def get_results(self):
        return {
            'produced': self.producer.items_produced if self.producer else 0,
            'consumed': self.consumer.items_consumed if self.consumer else 0,
            'destination_items': self.destination.get_all()
        }


def demo():
    test_data = [f"item_{i}" for i in range(1, 16)]
    
    pipeline = ProducerConsumerPipeline(test_data, queue_size=5)
    results = pipeline.run()
    
    print("\nFinal destination contents:")
    
    for item in results['destination_items']:
        print(f"  - {item}")


if __name__ == "__main__":
    demo()
