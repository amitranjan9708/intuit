import unittest
import threading
import queue
import time
from producer_consumer import (
    DataContainer, 
    Producer, 
    Consumer, 
    ProducerConsumerPipeline
)


class TestDataContainer(unittest.TestCase):
    
    def test_empty_container(self):
        container = DataContainer("test")
        self.assertTrue(container.is_empty())

        self.assertEqual(container.size(), 0)
    

    def test_add_and_pop(self):
        container = DataContainer("test")
        container.add("a")
        container.add("b")
        
        self.assertEqual(container.size(), 2)
        self.assertEqual(container.pop(), "a")
        self.assertEqual(container.pop(), "b")
        self.assertIsNone(container.pop())
    
    def test_init_with_items(self):
        container = DataContainer("test", ["x", "y", "z"])
        self.assertEqual(container.size(), 3)

        self.assertEqual(container.get_all(), ["x", "y", "z"])
    
    def test_thread_safety(self):
        container = DataContainer("test")
        errors = []
        
        def add_items():
            try:
                for i in range(100):
                    container.add(f"item_{i}")
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=add_items) for _ in range(5)]
        for t in threads:
            t.start()

        for t in threads:
            t.join()
        
        self.assertEqual(len(errors), 0)
        self.assertEqual(container.size(), 500)


class TestProducer(unittest.TestCase):
    
    def test_produces_all_items(self):
        source = DataContainer("src", ["a", "b", "c"])
        q = queue.Queue()
        done = threading.Event()
        
        producer = Producer(source, q, done, delay_range=(0, 0))
        producer.start()
        producer.join(timeout=2)
        
        self.assertTrue(done.is_set())
        self.assertEqual(producer.items_produced, 3)
        self.assertEqual(q.qsize(), 3)


    
    def test_empty_source(self):
        source = DataContainer("src", [])
        q = queue.Queue()
        done = threading.Event()
        
        producer = Producer(source, q, done, delay_range=(0, 0))
        producer.start()
        producer.join(timeout=1)
        
        self.assertTrue(done.is_set())
        self.assertEqual(producer.items_produced, 0)


class TestConsumer(unittest.TestCase):
    
    def test_consumes_all_items(self):
        dest = DataContainer("dst")

        q = queue.Queue()
        done = threading.Event()
        
        for item in ["x", "y", "z"]:
            q.put(item)
        
        done.set()
        
        consumer = Consumer(dest, q, done, delay_range=(0, 0))
        consumer.start()
        consumer.join(timeout=2)
        
        self.assertEqual(consumer.items_consumed, 3)
        self.assertEqual(dest.size(), 3)
    
    def test_waits_for_producer(self):
        dest = DataContainer("dst")
        q = queue.Queue()
        done = threading.Event()
        
        consumer = Consumer(dest, q, done, delay_range=(0, 0))
        consumer.start()
        
        time.sleep(0.2)
        
        q.put("late_item")
        done.set()
        
        consumer.join(timeout=2)
        
        self.assertEqual(consumer.items_consumed, 1)
        self.assertEqual(dest.get_all(), ["late_item"])


class TestProducerConsumerPipeline(unittest.TestCase):
    
    def test_complete_transfer(self):
        data = list(range(20))
        pipeline = ProducerConsumerPipeline(data, queue_size=5)
        results = pipeline.run()
        
        self.assertEqual(results['produced'], 20)
        self.assertEqual(results['consumed'], 20)
        self.assertEqual(sorted(results['destination_items']), data)
    
    def test_empty_source(self):
        pipeline = ProducerConsumerPipeline([], queue_size=5)
        results = pipeline.run()
        
        self.assertEqual(results['produced'], 0)
        self.assertEqual(results['consumed'], 0)

        self.assertEqual(results['destination_items'], [])
    
    def test_single_item(self):
        pipeline = ProducerConsumerPipeline(["only_one"], queue_size=5)
        results = pipeline.run()
        
        self.assertEqual(results['consumed'], 1)
        self.assertEqual(results['destination_items'], ["only_one"])
    
    def test_queue_bounded(self):
        data = list(range(50))
        pipeline = ProducerConsumerPipeline(data, queue_size=2)
        results = pipeline.run()
        
        self.assertEqual(results['consumed'], 50)


class TestConcurrency(unittest.TestCase):
    
    def test_high_volume(self):
        data = [f"data_{i}" for i in range(200)]
        pipeline = ProducerConsumerPipeline(data, queue_size=10)
        results = pipeline.run()
        
        self.assertEqual(results['produced'], 200)
        self.assertEqual(results['consumed'], 200)

        
    
    def test_multiple_runs(self):
        for run in range(3):
            data = list(range(10))
            pipeline = ProducerConsumerPipeline(data)
            results = pipeline.run()
            
            self.assertEqual(results['consumed'], 10, f"Failed on run {run}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
