# Phase 6 — Python Concurrency: Complete Deep Dive

## Table of Contents
1. [Foundation: GIL, CPU-bound vs IO-bound](#foundation)
2. [Threading](#threading)
3. [Multiprocessing](#multiprocessing)
4. [subprocess](#subprocess)
5. [asyncio & Event Loop](#asyncio)
6. [TaskGroup & Structured Concurrency](#taskgroup)
7. [Future](#future)
8. [Executor](#executor)
9. [Locks](#locks)
10. [Semaphores](#semaphores)
11. [Queues](#queues)
12. [Cancellation](#cancellation)
13. [Backpressure](#backpressure)
14. [Java Comparison Summary](#java-comparison)

---

## Foundation: GIL, CPU-bound vs IO-bound {#foundation}

### The GIL (Global Interpreter Lock)

```python
"""
THE GIL - Global Interpreter Lock
=================================
What: A mutex that protects access to Python objects, preventing multiple 
     native threads from executing Python bytecodes at once.

Why: CPython's memory management (reference counting) is not thread-safe.
     The GIL ensures only one thread executes Python code at a time.

Impact: 
- IO-bound tasks: GIL is released during IO operations → threading works!
- CPU-bound tasks: GIL blocks other threads → threading is useless!

Java Comparison: Java has NO GIL. True parallel execution on multiple cores.
"""

import sys
import threading

# Check if CPython (has GIL) vs other implementations
print(f"Python implementation: {sys.implementation.name}")
print(f"Has GIL: {sys.implementation.name == 'cpython'}")


def demonstrate_gil_behavior():
    """
    Demonstrates that CPU-bound threads DON'T run in parallel due to GIL
    """
    import time
    
    # CPU-bound work
    def count(n):
        while n > 0:
            n -= 1
    
    # Single thread
    start = time.time()
    count(50_000_000)
    single_time = time.time() - start
    
    # Two threads (should be ~2x faster if parallel, but same due to GIL)
    start = time.time()
    t1 = threading.Thread(target=count, args=(25_000_000,))
    t2 = threading.Thread(target=count, args=(25_000_000,))
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    thread_time = time.time() - start
    
    print(f"\nGIL Demonstration:")
    print(f"Single thread: {single_time:.3f}s")
    print(f"Two threads:   {thread_time:.3f}s")
    print(f"Speedup:       {single_time/thread_time:.2f}x (should be ~2x without GIL)")
    print(f"Conclusion:    Threads DON'T help with CPU-bound work in CPython!")

demonstrate_gil_behavior()
```

```
Output:
Python implementation: cpython
Has GIL: True

GIL Demonstration:
Single thread: 1.234s
Two threads:   1.312s
Speedup:       0.94x (should be ~2x without GIL)
Conclusion:    Threads DON'T help with CPU-bound work in CPython!
```

### CPU-bound vs IO-bound

```python
"""
CPU-BOUND vs IO-BOUND
=====================

CPU-BOUND: Task limited by CPU speed
- Mathematical calculations
- Image processing
- Data compression
- Machine learning training
→ SOLUTION: multiprocessing (bypasses GIL)

IO-BOUND: Task limited by waiting for external resources
- Network requests
- File operations
- Database queries
- User input
→ SOLUTION: threading OR asyncio (GIL released during IO)
"""

import time
import threading
import multiprocessing
import asyncio


def cpu_bound_task(n):
    """Pure CPU work - GIL blocks other Python threads"""
    result = 0
    for i in range(n):
        result += i ** 2
    return result


async def io_bound_task(url):
    """Simulates network IO - GIL is released during await"""
    print(f"Fetching {url}...")
    await asyncio.sleep(2)  # Simulates network latency
    print(f"Finished {url}")
    return f"Data from {url}"


def compare_cpu_bound_approaches():
    """Compare threading vs multiprocessing for CPU-bound work"""
    n = 10_000_000
    
    # Baseline: Sequential
    start = time.time()
    cpu_bound_task(n)
    cpu_bound_task(n)
    sequential = time.time() - start
    
    # Threading: NO improvement (GIL blocks)
    start = time.time()
    t1 = threading.Thread(target=cpu_bound_task, args=(n,))
    t2 = threading.Thread(target=cpu_bound_task, args=(n,))
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    threaded = time.time() - start
    
    # Multiprocessing: REAL improvement (separate GIL per process)
    start = time.time()
    p1 = multiprocessing.Process(target=cpu_bound_task, args=(n,))
    p2 = multiprocessing.Process(target=cpu_bound_task, args=(n,))
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    multiprocess = time.time() - start
    
    print("\n" + "="*60)
    print("CPU-BOUND TASK COMPARISON")
    print("="*60)
    print(f"Sequential:    {sequential:.3f}s (baseline)")
    print(f"Threading:     {threaded:.3f}s ({sequential/threaded:.2f}x) ← GIL blocks!")
    print(f"Multiprocess:  {multiprocess:.3f}s ({sequential/multiprocess:.2f}x) ← True parallel!")
    print("="*60)


async def compare_io_bound_approaches():
    """Compare sequential vs asyncio for IO-bound work"""
    urls = ["http://api1.com", "http://api2.com", "http://api3.com"]
    
    # Sequential: Each waits 2s = 6s total
    start = time.time()
    for url in urls:
        await io_bound_task(url)
    sequential = time.time() - start
    
    # Concurrent: All wait together = 2s total
    start = time.time()
    tasks = [io_bound_task(url) for url in urls]
    await asyncio.gather(*tasks)
    concurrent = time.time() - start
    
    print("\n" + "="*60)
    print("IO-BOUND TASK COMPARISON")
    print("="*60)
    print(f"Sequential:  {sequential:.3f}s (baseline)")
    print(f"Asyncio:     {concurrent:.3f}s ({sequential/concurrent:.2f}x) ← Concurrent IO!")
    print("="*60)


if __name__ == "__main__":
    compare_cpu_bound_approaches()
    asyncio.run(compare_io_bound_approaches())
```

### Decision Flowchart

```python
"""
CONCURRENCY DECISION TREE FOR PYTHON
=====================================

                    Your Task
                       │
                       ▼
              ┌─────────────────┐
              │  What's blocking? │
              └────────┬────────┘
                       │
         ┌─────────────┼─────────────┐
         ▼                           ▼
    ┌─────────┐                ┌─────────┐
    │ CPU     │                │ IO      │
    │ Bound   │                │ Bound   │
    └────┬────┘                └────┬────┘
         │                          │
         ▼                          ▼
  ┌─────────────┐          ┌───────────────────┐
  │Multiprocessing│        │ Need many (1000+)? │
  │              │          └─────────┬─────────┘
  └─────────────┘                    │
                           ┌─────────┴─────────┐
                           ▼                   ▼
                      ┌─────────┐         ┌─────────┐
                      │   YES   │         │   NO    │
                      │ asyncio │         │threading│
                      └─────────┘         └─────────┘

JAVA COMPARISON:
- Java: threads work for BOTH (no GIL)
- Java IO-bound: traditional threads OR virtual threads (Java 21+)
- Java CPU-bound: traditional threads OR parallel streams
"""

# Quick reference function
def get_recommendation(task_type: str, scale: int) -> str:
    if task_type == "cpu":
        return "Use multiprocessing.Process or ProcessPoolExecutor"
    elif task_type == "io" and scale > 1000:
        return "Use asyncio (efficient for thousands of concurrent operations)"
    elif task_type == "io":
        return "Use threading or ThreadPoolExecutor (simpler for moderate scale)"
    return "Unknown task type"

print(get_recommendation("cpu", 10))
print(get_recommendation("io", 5000))
print(get_recommendation("io", 50))
```

---

## Threading {#threading}

```python
"""
THREADING MODULE
================
Python's threading module provides thread-based parallelism.
Remember: Due to GIL, only useful for IO-bound tasks!
"""

import threading
import time
import logging
from threading import Thread, Lock, RLock, Event, Condition, Barrier
from concurrent.futures import ThreadPoolExecutor

logging.basicConfig(level=logging.INFO, format='%(threadName)s: %(message)s')


# =============================================================================
# 1. BASIC THREAD CREATION
# =============================================================================

def basic_thread_example():
    """Three ways to create threads"""
    
    # Method 1: Function target
    def worker(name):
        time.sleep(0.5)
        print(f"Worker {name} done")
    
    t1 = Thread(target=worker, args=("A",))
    
    # Method 2: Subclass Thread
    class WorkerThread(Thread):
        def __init__(self, name):
            super().__init__()
            self.name = name
            
        def run(self):
            time.sleep(0.5)
            print(f"WorkerThread {self.name} done")
    
    t2 = WorkerThread("B")
    
    # Method 3: Lambda (for simple cases)
    t3 = Thread(target=lambda: print("Lambda thread done"))
    
    # Start all threads
    t1.start()
    t2.start()
    t3.start()
    
    # Wait for completion
    t1.join()
    t2.join()
    t3.join()
    print("All basic threads complete")


# =============================================================================
# 2. DAEMON THREADS
# =============================================================================

def daemon_thread_example():
    """
    Daemon threads are killed when main program exits.
    Non-daemon threads keep program alive until they finish.
    """
    
    def long_running_task():
        for i in range(10):
            print(f"Working... {i}")
            time.sleep(0.5)
    
    # Non-daemon: program waits for it
    t1 = Thread(target=long_running_task)
    t1.daemon = False  # default
    
    # Daemon: program exits immediately, thread is killed
    t2 = Thread(target=long_running_task)
    t2.daemon = True
    
    t2.start()  # Will be killed when main exits
    # t1.start()  # Uncomment to keep program alive
    print("Main exiting (daemon thread will be killed)")


# =============================================================================
# 3. THREAD WITH RETURN VALUE (using shared state)
# =============================================================================

def thread_return_value_example():
    """Threads can't return values directly - use shared state"""
    
    result = {}
    result_lock = Lock()
    
    def compute(key, value):
        time.sleep(0.5)  # Simulate work
        with result_lock:
            result[key] = value * 2
    
    threads = [
        Thread(target=compute, args=("a", 10)),
        Thread(target=compute, args=("b", 20)),
        Thread(target=compute, args=("c", 30)),
    ]
    
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    
    print(f"Results: {result}")  # {'a': 20, 'b': 40, 'c': 60}


# =============================================================================
# 4. THREAD LOCAL STORAGE
# =============================================================================

def thread_local_example():
    """Each thread has its own copy of data"""
    
    thread_local = threading.local()
    
    def process_request(request_id):
        # Each thread gets its own request_id
        thread_local.request_id = request_id
        
        for i in range(3):
            time.sleep(0.1)
            print(f"Thread {threading.current_thread().name} "
                  f"processing request {thread_local.request_id}, step {i}")
    
    threads = [
        Thread(target=process_request, args=(101,), name="Thread-101"),
        Thread(target=process_request, args=(202,), name="Thread-202"),
    ]
    
    for t in threads:
        t.start()
    for t in threads:
        t.join()


# =============================================================================
# 5. THREAD IDENTIFICATION
# =============================================================================

def thread_identification_example():
    """Various ways to identify threads"""
    
    def show_identity():
        print(f"Name: {threading.current_thread().name}")
        print(f"Ident: {threading.get_ident()}")
        print(f"Native ID: {threading.current_thread().native_id}")
        print(f"Is alive: {threading.current_thread().is_alive()}")
        print(f"Is daemon: {threading.current_thread().daemon}")
        print("-" * 40)
    
    print("MAIN THREAD:")
    show_identity()
    
    print("WORKER THREAD:")
    t = Thread(target=show_identity, name="MyWorker")
    t.start()
    t.join()
    
    print(f"Active threads: {threading.active_count()}")
    print(f"All threads: {[t.name for t in threading.enumerate()]}")


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON THREADING
=========================

Python:
```python
import threading

def worker():
    print("Working")

t = threading.Thread(target=worker)
t.start()
t.join()
```

Java:
```java
class Worker implements Runnable {
    public void run() {
        System.out.println("Working");
    }
}

Thread t = new Thread(new Worker());
t.start();
t.join();
```

OR Java 8+:
```java
Thread t = new Thread(() -> System.out.println("Working"));
t.start();
t.join();
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ True Parallelism    │ NO (GIL)           │ YES                │
│ Daemon threads      │ daemon=True        │ setDaemon(true)    │
│ Thread naming       │ name="..."         │ setName("...")     │
│ Thread local        │ threading.local()  │ ThreadLocal<T>     │
│ Exception handling  │ Silent failure!    │ UncaughtExceptionHandler │
│ Inheritance         │ Thread subclass    │ Thread/Runnable    │
│ Virtual threads     │ N/A                │ Java 21+           │
└─────────────────────┴────────────────────┴────────────────────┘

CRITICAL: Python threads silently swallow exceptions!
You MUST handle exceptions inside the thread function.
"""

def thread_exception_handling():
    """Demonstrates the silent exception problem"""
    
    def faulty_worker():
        raise ValueError("Something went wrong!")
    
    # This will NOT raise an error in the main thread!
    t = Thread(target=faulty_worker)
    t.start()
    t.join()
    print("Main continues - exception was SILENTLY ignored!")
    
    # Solution: Catch and store exceptions
    class ThreadWithException(Thread):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.exception = None
            
        def run(self):
            try:
                if self._target:
                    self._target(*self._args, **self._kwargs)
            except Exception as e:
                self.exception = e
    
    t = ThreadWithException(target=faulty_worker)
    t.start()
    t.join()
    
    if t.exception:
        print(f"Caught exception: {t.exception}")
        # Re-raise if needed
        # raise t.exception


if __name__ == "__main__":
    print("=" * 60)
    print("BASIC THREAD EXAMPLE")
    print("=" * 60)
    basic_thread_example()
    
    print("\n" + "=" * 60)
    print("THREAD RETURN VALUE EXAMPLE")
    print("=" * 60)
    thread_return_value_example()
    
    print("\n" + "=" * 60)
    print("THREAD LOCAL EXAMPLE")
    print("=" * 60)
    thread_local_example()
    
    print("\n" + "=" * 60)
    print("THREAD IDENTIFICATION EXAMPLE")
    print("=" * 60)
    thread_identification_example()
    
    print("\n" + "=" * 60)
    print("THREAD EXCEPTION HANDLING")
    print("=" * 60)
    thread_exception_handling()
```

---

## Multiprocessing {#multiprocessing}

```python
"""
MULTIPROCESSING MODULE
======================
Bypasses GIL by using separate processes, each with its own Python interpreter
and GIL. True parallelism for CPU-bound tasks!
"""

import multiprocessing
import time
from multiprocessing import Process, Pool, Queue, Pipe, Value, Array, Manager
import os


# =============================================================================
# 1. BASIC PROCESS CREATION
# =============================================================================

def basic_process_example():
    """Creating and managing processes"""
    
    def worker(process_id):
        print(f"Process {process_id}: PID={os.getpid()}, Parent PID={os.getppid()}")
        time.sleep(1)
        print(f"Process {process_id} done")
    
    processes = []
    for i in range(3):
        p = Process(target=worker, args=(i,))
        processes.append(p)
        p.start()
    
    for p in processes:
        p.join()
    
    print(f"Main process PID: {os.getpid()}")


# =============================================================================
# 2. PROCESS WITH RETURN VALUE
# =============================================================================

def process_return_example():
    """Processes CAN have return values via Pool"""
    
    def square(x):
        return x * x
    
    # Method 1: Using Pool.map (easiest)
    with Pool(processes=4) as pool:
        results = pool.map(square, [1, 2, 3, 4, 5])
        print(f"Pool.map results: {results}")
    
    # Method 2: Using Pool.apply_async (non-blocking)
    with Pool(processes=4) as pool:
        async_results = [pool.apply_async(square, (x,)) for x in [1, 2, 3, 4, 5]]
        results = [r.get() for r in async_results]
        print(f"apply_async results: {results}")
    
    # Method 3: Using Pool.starmap (for multiple arguments)
    def add(x, y):
        return x + y
    
    with Pool(processes=4) as pool:
        results = pool.starmap(add, [(1, 2), (3, 4), (5, 6)])
        print(f"starmap results: {results}")


# =============================================================================
# 3. SHARED MEMORY - Value and Array
# =============================================================================

def shared_memory_example():
    """Processes don't share memory by default - use Value/Array"""
    
    # 'i' = signed int, 'd' = double
    counter = Value('i', 0)
    numbers = Array('i', [0] * 5)
    
    def increment_counter(counter, numbers, index):
        for _ in range(1000):
            counter.value += 1
            numbers[index] += 1
    
    processes = []
    for i in range(5):
        p = Process(target=increment_counter, args=(counter, numbers, i))
        processes.append(p)
        p.start()
    
    for p in processes:
        p.join()
    
    print(f"Counter (expected 5000): {counter.value}")  # May be wrong without lock!
    print(f"Numbers: {list(numbers)}")


# =============================================================================
# 4. SHARED MEMORY - Manager (more flexible)
# =============================================================================

def manager_example():
    """Manager provides dict, list, and other shared objects"""
    
    with Manager() as manager:
        shared_dict = manager.dict()
        shared_list = manager.list()
        
        def worker(worker_id, shared_dict, shared_list):
            shared_dict[f"worker_{worker_id}"] = f"data_{worker_id}"
            shared_list.append(worker_id)
        
        processes = [
            Process(target=worker, args=(i, shared_dict, shared_list))
            for i in range(5)
        ]
        
        for p in processes:
            p.start()
        for p in processes:
            p.join()
        
        print(f"Shared dict: {dict(shared_dict)}")
        print(f"Shared list: {list(shared_list)}")


# =============================================================================
# 5. INTER-PROCESS COMMUNICATION - Queue
# =============================================================================

def ipc_queue_example():
    """Multiprocessing.Queue for process-safe communication"""
    
    def producer(queue, items):
        for item in items:
            queue.put(item)
            print(f"Produced: {item}")
        queue.put(None)  # Sentinel to signal completion
    
    def consumer(queue, consumer_id):
        while True:
            item = queue.get()
            if item is None:
                queue.put(None)  # Pass sentinel to other consumers
                break
            print(f"Consumer {consumer_id} consumed: {item}")
            time.sleep(0.1)  # Simulate processing
    
    queue = Queue()
    
    # Start consumers
    consumers = [Process(target=consumer, args=(queue, i)) for i in range(2)]
    for c in consumers:
        c.start()
    
    # Start producer
    producer_p = Process(target=producer, args=(queue, list(range(10))))
    producer_p.start()
    
    producer_p.join()
    for c in consumers:
        c.join()
    
    print("Queue example complete")


# =============================================================================
# 6. INTER-PROCESS COMMUNICATION - Pipe
# =============================================================================

def ipc_pipe_example():
    """Pipe for two-way communication between two processes"""
    
    def sender(conn):
        for i in range(5):
            conn.send(f"Message {i}")
            print(f"Sent: Message {i}")
            time.sleep(0.1)
        conn.send("DONE")
        conn.close()
    
    def receiver(conn):
        while True:
            msg = conn.recv()
            print(f"Received: {msg}")
            if msg == "DONE":
                break
        conn.close()
    
    # Pipe returns two connection objects
    parent_conn, child_conn = Pipe()
    
    p1 = Process(target=sender, args=(child_conn,))
    p2 = Process(target=receiver, args=(parent_conn,))
    
    p1.start()
    p2.start()
    
    p1.join()
    p2.join()


# =============================================================================
# 7. PROCESS POOL PATTERNS
# =============================================================================

def pool_patterns_example():
    """Common Pool usage patterns"""
    
    def expensive_computation(n):
        """Simulate expensive CPU work"""
        return sum(i * i for i in range(n))
    
    # Pattern 1: map - simple, ordered results
    with Pool(4) as pool:
        results = pool.map(expensive_computation, [1000, 2000, 3000, 4000])
        print(f"map (ordered): {results}")
    
    # Pattern 2: map_async - non-blocking
    with Pool(4) as pool:
        result = pool.map_async(expensive_computation, [1000, 2000, 3000, 4000])
        print("Doing other work while pool processes...")
        print(f"map_async: {result.get()}")  # Blocks until ready
    
    # Pattern 3: imap - lazy iteration
    with Pool(4) as pool:
        for result in pool.imap(expensive_computation, [1000, 2000, 3000, 4000]):
            print(f"imap (one at a time): {result}")
    
    # Pattern 4: imap_unordered - faster if order doesn't matter
    with Pool(4) as pool:
        for result in pool.imap_unordered(expensive_computation, [4000, 1000, 3000, 2000]):
            print(f"imap_unordered (any order): {result}")


# =============================================================================
# 8. PROCESS POOL WITH CALLBACKS
# =============================================================================

def pool_callback_example():
    """Callbacks for async results"""
    
    results = []
    results_lock = multiprocessing.Lock()
    
    def callback(result):
        with results_lock:
            results.append(result)
        print(f"Callback received: {result}")
    
    def error_callback(error):
        print(f"Error callback: {error}")
    
    def may_fail(x):
        if x == 3:
            raise ValueError("I don't like 3!")
        return x * x
    
    with Pool(4) as pool:
        for i in range(5):
            pool.apply_async(
                may_fail, 
                args=(i,), 
                callback=callback,
                error_callback=error_callback
            )
        pool.close()
        pool.join()
    
    print(f"All successful results: {results}")


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON MULTIPROCESSING
===============================

Python has built-in multiprocessing module.
Java has NO direct equivalent - processes are OS-level, not language-level.

Java alternatives for CPU-bound parallelism:
1. Thread pool with ExecutorService (works because no GIL!)
2. Parallel Streams
3. ForkJoinPool

Python:
```python
from multiprocessing import Pool

def work(x):
    return x * x

with Pool(4) as pool:
    results = pool.map(work, [1, 2, 3, 4])
```

Java (parallel streams - simpler):
```java
List<Integer> results = IntStream.range(1, 5)
    .parallel()
    .map(x -> x * x)
    .boxed()
    .collect(Collectors.toList());
```

Java (ExecutorService):
```java
ExecutorService executor = Executors.newFixedThreadPool(4);
List<Future<Integer>> futures = new ArrayList<>();

for (int i = 1; i <= 4; i++) {
    final int x = i;
    futures.add(executor.submit(() -> x * x));
}

List<Integer> results = futures.stream()
    .map(Future::get)
    .collect(Collectors.toList());
executor.shutdown();
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ True parallelism    │ Processes only     │ Threads work!      │
│ Memory sharing      │ Explicit (Manager) │ Automatic          │
│ Startup cost        │ High (new interp)  │ Low (threads)      │
│ IPC mechanisms      │ Queue, Pipe, Value │ Just use variables!│
│ Pickling required   │ YES (data transfer)│ NO                 │
│ Fork vs Spawn       │ Configurable       │ N/A                │
└─────────────────────┴────────────────────┴────────────────────┘
"""

# =============================================================================
# IMPORTANT: Windows vs Unix fork behavior
# =============================================================================

def demonstrate_start_methods():
    """
    Process start methods:
    - 'fork' (Unix default): Copies parent process memory (fast but unsafe)
    - 'spawn' (Windows default): Fresh Python interpreter (safe but slow)
    - 'forkserver': Intermediate process forks (balanced)
    """
    print(f"Default start method: {multiprocessing.get_start_method()}")
    print(f"Available methods: {multiprocessing.get_all_start_methods()}")
    
    # Set method before creating any processes
    # multiprocessing.set_start_method('spawn')  # Uncomment to change


if __name__ == "__main__":
    # CRITICAL: On Windows, process code MUST be inside if __name__ == "__main__"
    # This is because Windows uses 'spawn' which re-imports the module
    
    print("=" * 60)
    print("BASIC PROCESS EXAMPLE")
    print("=" * 60)
    basic_process_example()
    
    print("\n" + "=" * 60)
    print("PROCESS RETURN EXAMPLE")
    print("=" * 60)
    process_return_example()
    
    print("\n" + "=" * 60)
    print("SHARED MEMORY EXAMPLE")
    print("=" * 60)
    shared_memory_example()
    
    print("\n" + "=" * 60)
    print("MANAGER EXAMPLE")
    print("=" * 60)
    manager_example()
    
    print("\n" + "=" * 60)
    print("IPC QUEUE EXAMPLE")
    print("=" * 60)
    ipc_queue_example()
    
    print("\n" + "=" * 60)
    print("POOL PATTERNS EXAMPLE")
    print("=" * 60)
    pool_patterns_example()
    
    print("\n" + "=" * 60)
    print("POOL CALLBACK EXAMPLE")
    print("=" * 60)
    pool_callback_example()
    
    demonstrate_start_methods()
```

---

## subprocess {#subprocess}

```python
"""
SUBPROCESS MODULE
=================
Run external commands and interact with their input/output.
This is for running OTHER PROGRAMS, not for Python concurrency!
"""

import subprocess
import os
import time


# =============================================================================
# 1. BASIC COMMAND EXECUTION
# =============================================================================

def basic_subprocess_example():
    """Different ways to run commands"""
    
    # Method 1: run() - Recommended for most cases (Python 3.5+)
    result = subprocess.run(
        ["echo", "Hello World"],  # List form (safer, no shell injection)
        capture_output=True,      # Capture stdout and stderr
        text=True,                # Return strings instead of bytes
        check=True                # Raise CalledProcessError on non-zero exit
    )
    print(f"run() stdout: {result.stdout.strip()}")
    print(f"returncode: {result.returncode}")
    
    # Method 2: run() with shell=True (convenient but DANGEROUS)
    # WARNING: Shell injection vulnerability!
    result = subprocess.run(
        "echo 'Hello from shell' && echo 'Second line'",
        shell=True,
        capture_output=True,
        text=True
    )
    print(f"shell=True: {result.stdout.strip()}")
    
    # Method 3: check_output() - Simpler when you just want output
    output = subprocess.check_output(["ls", "-la"], text=True)
    print(f"check_output(): {output[:100]}...")
    
    # Method 4: check_call() - Just check if command succeeds
    subprocess.check_call(["true"])  # Always succeeds
    print("check_call() succeeded")


# =============================================================================
# 2. HANDLING ERRORS
# =============================================================================

def error_handling_example():
    """Handling command failures"""
    
    try:
        subprocess.run(
            ["ls", "/nonexistent/directory"],
            check=True,
            capture_output=True,
            text=True
        )
    except subprocess.CalledProcessError as e:
        print(f"Command failed with code {e.returncode}")
        print(f"stderr: {e.stderr}")
    
    # Ignore errors
    result = subprocess.run(
        ["false"],  # Command that always fails
        capture_output=True,
        text=True
    )
    print(f"Ignored error, returncode: {result.returncode}")


# =============================================================================
# 3. WORKING DIRECTORY AND ENVIRONMENT
# =============================================================================

def cwd_and_env_example():
    """Control working directory and environment variables"""
    
    # Custom working directory
    result = subprocess.run(
        ["pwd"],
        capture_output=True,
        text=True,
        cwd="/tmp"  # Run in /tmp
    )
    print(f"Working directory: {result.stdout.strip()}")
    
    # Custom environment
    custom_env = os.environ.copy()
    custom_env["MY_VAR"] = "hello"
    
    result = subprocess.run(
        ["sh", "-c", "echo $MY_VAR"],
        capture_output=True,
        text=True,
        env=custom_env
    )
    print(f"Custom env: {result.stdout.strip()}")


# =============================================================================
# 4. Popen - ADVANCED CONTROL
# =============================================================================

def popen_example():
    """Popen for fine-grained control over the subprocess"""
    
    # Streaming output line by line (good for long-running commands)
    process = subprocess.Popen(
        ["python3", "-c", "for i in range(5): print(f'Line {i}'); import time; time.sleep(0.5)"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1  # Line buffered
    )
    
    print("Streaming output:")
    for line in process.stdout:
        print(f"  >> {line.strip()}")
    
    process.wait()
    print(f"Exit code: {process.returncode}")


# =============================================================================
# 5. PIPES AND CHAINING COMMANDS
# =============================================================================

def piping_example():
    """Pipe output of one command to another"""
    
    # Method 1: Use shell (simple but insecure)
    result = subprocess.run(
        "echo 'hello world' | tr 'a-z' 'A-Z'",
        shell=True,
        capture_output=True,
        text=True
    )
    print(f"Shell piping: {result.stdout.strip()}")
    
    # Method 2: Manual piping (secure)
    p1 = subprocess.Popen(
        ["echo", "hello world"],
        stdout=subprocess.PIPE,
        text=True
    )
    p2 = subprocess.Popen(
        ["tr", "a-z", "A-Z"],
        stdin=p1.stdout,
        stdout=subprocess.PIPE,
        text=True
    )
    p1.stdout.close()  # Allow p1 to receive SIGPIPE if p2 exits
    output = p2.communicate()[0]
    print(f"Manual piping: {output.strip()}")


# =============================================================================
# 6. INTERACTIVE SUBPROCESS
# =============================================================================

def interactive_example():
    """Send input to subprocess and read output"""
    
    # Simple interaction with input()
    process = subprocess.Popen(
        ["python3", "-c", "name = input('Enter name: '); print(f'Hello, {name}!')"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    stdout, stderr = process.communicate(input="Alice\n")
    print(f"Interaction result: {stdout.strip()}")


# =============================================================================
# 7. TIMEOUT HANDLING
# =============================================================================

def timeout_example():
    """Kill long-running commands"""
    
    try:
        subprocess.run(
            ["sleep", "10"],
            timeout=2,
            capture_output=True,
            text=True
        )
    except subprocess.TimeoutExpired as e:
        print(f"Command timed out after {e.timeout} seconds")
        print(f"Output so far: {e.stdout}")
        # Kill the process
        e.child.kill()
        e.child.wait()


# =============================================================================
# 8. RUNNING IN BACKGROUND
# =============================================================================

def background_process_example():
    """Run command without waiting"""
    
    # Start process in background
    process = subprocess.Popen(
        ["sleep", "5"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    print(f"Started PID: {process.pid}")
    print(f"Is running: {process.poll() is None}")  # None = still running
    
    # Do other work
    print("Doing other work...")
    time.sleep(1)
    
    # Wait for completion
    process.wait()
    print(f"Finished with code: {process.returncode}")


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON SUBPROCESS
==========================

Python:
```python
import subprocess

result = subprocess.run(
    ["ls", "-la"],
    capture_output=True,
    text=True,
    check=True
)
print(result.stdout)
```

Java:
```java
ProcessBuilder pb = new ProcessBuilder("ls", "-la");
Process process = pb.start();

try (BufferedReader reader = new BufferedReader(
        new InputStreamReader(process.getInputStream()))) {
    String line;
    while ((line = reader.readLine()) != null) {
        System.out.println(line);
    }
}

int exitCode = process.waitFor();
```

Java 9+ (simpler):
```java
Process process = new ProcessBuilder("ls", "-la").start();
String output = new String(process.getInputStream().readAllBytes());
int exitCode = process.waitFor();
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ Simple execution    │ run()              │ ProcessBuilder     │
│ Shell commands      │ shell=True         │ No direct equiv    │
│ Timeout             │ timeout=5          │ waitFor(5, SECONDS)│
│ Capture output      │ capture_output=True│ getInputStream()   │
│ Environment         │ env=dict           │ pb.environment()   │
│ Working directory   │ cwd="..."          │ pb.directory(...)  │
│ Pipe chaining       │ Manual or shell    │ Manual only        │
└─────────────────────┴────────────────────┴────────────────────┘
"""


if __name__ == "__main__":
    print("=" * 60)
    print("BASIC SUBPROCESS EXAMPLE")
    print("=" * 60)
    basic_subprocess_example()
    
    print("\n" + "=" * 60)
    print("ERROR HANDLING EXAMPLE")
    print("=" * 60)
    error_handling_example()
    
    print("\n" + "=" * 60)
    print("CWD AND ENV EXAMPLE")
    print("=" * 60)
    cwd_and_env_example()
    
    print("\n" + "=" * 60)
    print("POPEN EXAMPLE")
    print("=" * 60)
    popen_example()
    
    print("\n" + "=" * 60)
    print("PIPING EXAMPLE")
    print("=" * 60)
    piping_example()
    
    print("\n" + "=" * 60)
    print("INTERACTIVE EXAMPLE")
    print("=" * 60)
    interactive_example()
    
    print("\n" + "=" * 60)
    print("TIMEOUT EXAMPLE")
    print("=" * 60)
    timeout_example()
```

---

## asyncio & Event Loop {#asyncio}

```python
"""
ASYNCIO MODULE
==============
Asynchronous I/O using coroutines. Single-threaded, event-driven concurrency.
Perfect for IO-bound tasks with thousands of concurrent operations.
"""

import asyncio
import time
import random
from datetime import datetime


# =============================================================================
# 1. BASIC COROUTINES AND EVENT LOOP
# =============================================================================

async def basic_async_example():
    """The fundamentals of async/await"""
    
    # A coroutine function (defined with async def)
    async def say_hello(name, delay):
        print(f"{datetime.now().strftime('%H:%M:%S.%f')}: Hello {name}, waiting {delay}s")
        await asyncio.sleep(delay)  # Non-blocking sleep
        print(f"{datetime.now().strftime('%H:%M:%S.%f')}: Goodbye {name}")
        return f"Result for {name}"
    
    print("Starting...")
    start = time.time()
    
    # Run concurrently with gather
    results = await asyncio.gather(
        say_hello("Alice", 2),
        say_hello("Bob", 1),
        say_hello("Charlie", 3)
    )
    
    print(f"Total time: {time.time() - start:.2f}s (not 6s because concurrent!)")
    print(f"Results: {results}")


# =============================================================================
# 2. EVENT LOOP DEEP DIVE
# =============================================================================

async def event_loop_example():
    """Understanding the event loop"""
    
    # Get the current running event loop
    loop = asyncio.get_running_loop()
    print(f"Event loop: {loop}")
    print(f"Is running: {loop.is_running()}")
    print(f"Is closed: {loop.is_closed()}")
    
    # Low-level callback (not recommended for normal use)
    def callback():
        print("  Callback executed!")
    
    # Schedule callback to run soon
    loop.call_soon(callback)
    await asyncio.sleep(0)  # Let callback run
    
    # Schedule callback with delay
    loop.call_later(0.5, lambda: print("  Delayed callback!"))
    await asyncio.sleep(1)
    
    # Schedule at specific time
    when = loop.time() + 0.5
    loop.call_at(when, lambda: print("  Scheduled callback!"))
    await asyncio.sleep(1)


# =============================================================================
# 3. CREATING TASKS
# =============================================================================

async def task_example():
    """Different ways to create and manage tasks"""
    
    async def worker(worker_id):
        await asyncio.sleep(random.uniform(0.5, 2))
        return f"Worker {worker_id} done"
    
    # Method 1: asyncio.create_task() - fire and forget
    task1 = asyncio.create_task(worker(1))
    task2 = asyncio.create_task(worker(2))
    
    # Do other work while tasks run
    print("Tasks started, doing other work...")
    await asyncio.sleep(0.1)
    
    # Wait for specific tasks
    result1 = await task1
    result2 = await task2
    print(f"Task results: {result1}, {result2}")
    
    # Method 2: asyncio.gather() - wait for all, get results
    tasks = [asyncio.create_task(worker(i)) for i in range(3, 6)]
    results = await asyncio.gather(*tasks)
    print(f"Gather results: {results}")
    
    # Method 3: asyncio.wait() - more control over completion
    tasks = [asyncio.create_task(worker(i)) for i in range(6, 9)]
    done, pending = await asyncio.wait(tasks, timeout=1.5)
    print(f"Completed: {len(done)}, Pending: {len(pending)}")
    
    # Cancel pending tasks
    for task in pending:
        task.cancel()
    if pending:
        await asyncio.wait(pending)  # Wait for cancellation to complete


# =============================================================================
# 4. AWAITABLE TYPES
# =============================================================================

async def awaitable_types_example():
    """Different things you can await"""
    
    # 1. Coroutine (async function call)
    async def my_coroutine():
        await asyncio.sleep(0.1)
        return "coroutine result"
    
    result = await my_coroutine()
    print(f"Coroutine: {result}")
    
    # 2. Task
    task = asyncio.create_task(my_coroutine())
    result = await task
    print(f"Task: {result}")
    
    # 3. Future
    future = asyncio.Future()
    future.set_result("future result")
    result = await future
    print(f"Future: {result}")
    
    # 4. asyncio.sleep (returns a coroutine)
    await asyncio.sleep(0)
    print("sleep completed")
    
    # 5. asyncio.gather (returns a future-like)
    results = await asyncio.gather(my_coroutine(), my_coroutine())
    print(f"Gather: {results}")


# =============================================================================
# 5. ASYNC CONTEXT MANAGERS
# =============================================================================

async def async_context_manager_example():
    """Async with statement"""
    
    import aiohttp  # Would need: pip install aiohttp
    
    # Example of async context manager pattern
    class AsyncTimer:
        def __init__(self, name):
            self.name = name
            self.start = None
            
        async def __aenter__(self):
            self.start = time.time()
            print(f"[{self.name}] Starting...")
            return self
            
        async def __aexit__(self, exc_type, exc_val, exc_tb):
            elapsed = time.time() - self.start
            print(f"[{self.name}] Finished in {elapsed:.2f}s")
            return False  # Don't suppress exceptions
    
    async with AsyncTimer("operation1"):
        await asyncio.sleep(1)
    
    async with AsyncTimer("operation2"):
        await asyncio.sleep(0.5)


# =============================================================================
# 6. ASYNC ITERATORS AND GENERATORS
# =============================================================================

async def async_iterators_example():
    """Async for loops and async generators"""
    
    # Async generator
    async def async_range(n):
        for i in range(n):
            await asyncio.sleep(0.1)
            yield i
    
    print("Async iteration:")
    async for i in async_range(5):
        print(f"  Got: {i}")
    
    # Async comprehension (Python 3.6+)
    result = [i async for i in async_range(3)]
    print(f"Async comprehension: {result}")
    
    # With condition
    result = [i async for i in async_range(10) if i % 2 == 0]
    print(f"Filtered comprehension: {result}")


# =============================================================================
# 7. REAL-WORLD EXAMPLE: ASYNC HTTP CLIENT
# =============================================================================

async def async_http_example():
    """Simulating async HTTP requests (without external deps)"""
    
    # Simulated HTTP client
    class MockResponse:
        def __init__(self, url, status, data):
            self.url = url
            self.status = status
            self.data = data
    
    async def fetch(url):
        """Simulates an HTTP request"""
        await asyncio.sleep(random.uniform(0.5, 2))  # Network latency
        return MockResponse(url, 200, f"Data from {url}")
    
    urls = [
        "https://api.example.com/users",
        "https://api.example.com/posts",
        "https://api.example.com/comments",
        "https://api.example.com/likes",
        "https://api.example.com/shares",
    ]
    
    print(f"Fetching {len(urls)} URLs concurrently...")
    start = time.time()
    
    # Concurrent fetching
    tasks = [fetch(url) for url in urls]
    responses = await asyncio.gather(*tasks)
    
    elapsed = time.time() - start
    print(f"Completed in {elapsed:.2f}s (sequential would be ~{len(urls) * 1.25:.2f}s)")
    
    for resp in responses:
        print(f"  {resp.status}: {resp.data}")


# =============================================================================
# 8. ASYNC TIMEOUTS
# =============================================================================

async def timeout_example():
    """Handling timeouts in async code"""
    
    async def slow_operation():
        await asyncio.sleep(5)
        return "Done!"
    
    # Method 1: asyncio.wait_for
    try:
        result = await asyncio.wait_for(slow_operation(), timeout=1.0)
        print(result)
    except asyncio.TimeoutError:
        print("Operation timed out!")
    
    # Method 2: asyncio.timeout (Python 3.11+)
    try:
        async with asyncio.timeout(1.0):
            await slow_operation()
    except asyncio.TimeoutError:
        print("Timed out with asyncio.timeout!")


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON ASYNC
====================

Python asyncio:
```python
import asyncio

async def fetch_data():
    await asyncio.sleep(1)  # Non-blocking
    return "data"

async def main():
    result = await fetch_data()
    print(result)

asyncio.run(main())
```

Java (CompletableFuture):
```java
CompletableFuture<String> future = CompletableFuture.supplyAsync(() -> {
    try {
        Thread.sleep(1000);
    } catch (InterruptedException e) {
        throw new RuntimeException(e);
    }
    return "data";
});

future.thenAccept(System.out::println);
future.join(); // Wait
```

Java 21+ Virtual Threads:
```java
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    Future<String> future = executor.submit(() -> {
        Thread.sleep(1000);  // Doesn't block OS thread!
        return "data";
    });
    System.out.println(future.get());
}
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python asyncio     │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ Syntax              │ async/await        │ CompletableFuture  │
│                     │                    │ or virtual threads │
│ Event loop          │ Explicit           │ Implicit (ForkJoin)│
│ Cancellation        │ task.cancel()      │ future.cancel(true)│
│ Structured          │ TaskGroup (3.11+)  │ StructuredTaskScope│
│ Error handling      │ try/except         │ exceptionally()    │
│ Single-threaded     │ YES (by default)   │ Can use multiple   │
│ Ecosystem           │ Growing            │ Mature             │
└─────────────────────┴────────────────────┴────────────────────┘
"""


async def main():
    print("=" * 60)
    print("BASIC ASYNC EXAMPLE")
    print("=" * 60)
    await basic_async_example()
    
    print("\n" + "=" * 60)
    print("EVENT LOOP EXAMPLE")
    print("=" * 60)
    await event_loop_example()
    
    print("\n" + "=" * 60)
    print("TASK EXAMPLE")
    print("=" * 60)
    await task_example()
    
    print("\n" + "=" * 60)
    print("AWAITABLE TYPES EXAMPLE")
    print("=" * 60)
    await awaitable_types_example()
    
    print("\n" + "=" * 60)
    print("ASYNC CONTEXT MANAGER EXAMPLE")
    print("=" * 60)
    await async_context_manager_example()
    
    print("\n" + "=" * 60)
    print("ASYNC ITERATORS EXAMPLE")
    print("=" * 60)
    await async_iterators_example()
    
    print("\n" + "=" * 60)
    print("ASYNC HTTP EXAMPLE")
    print("=" * 60)
    await async_http_example()
    
    print("\n" + "=" * 60)
    print("TIMEOUT EXAMPLE")
    print("=" * 60)
    await timeout_example()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## TaskGroup & Structured Concurrency {#taskgroup}

```python
"""
TASKGROUP AND STRUCTURED CONCURRENCY
=====================================
Python 3.11+ introduces TaskGroup for structured concurrency.
All tasks are guaranteed to complete before the group exits.
"""

import asyncio
import random
from datetime import datetime


# =============================================================================
# 1. BASIC TASKGROUP USAGE
# =============================================================================

async def basic_taskgroup_example():
    """TaskGroup ensures all tasks complete before continuing"""
    
    async def task(name, duration):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {name} started")
        await asyncio.sleep(duration)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {name} finished")
        return f"{name}: {duration}s"
    
    print("Starting TaskGroup...")
    start = asyncio.get_event_loop().time()
    
    async with asyncio.TaskGroup() as tg:
        # Create tasks within the group
        t1 = tg.create_task(task("Task-1", 2))
        t2 = tg.create_task(task("Task-2", 1))
        t3 = tg.create_task(task("Task-3", 1.5))
    
    # All tasks are guaranteed to be done here
    elapsed = asyncio.get_event_loop().time() - start
    print(f"All tasks completed in {elapsed:.2f}s")
    print(f"Results: {t1.result()}, {t2.result()}, {t3.result()}")


# =============================================================================
# 2. ERROR HANDLING - OTHERS ARE CANCELLED
# =============================================================================

async def taskgroup_error_handling():
    """If one task fails, others are cancelled and exception is raised"""
    
    async def task(name, fail=False):
        try:
            await asyncio.sleep(0.5)
            if fail:
                raise ValueError(f"{name} failed!")
            await asyncio.sleep(1)
            return f"{name} succeeded"
        except asyncio.CancelledError:
            print(f"{name} was cancelled")
            raise  # Must re-raise CancelledError
    
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(task("Task-1"))
            tg.create_task(task("Task-2", fail=True))  # This fails
            tg.create_task(task("Task-3"))
    except ValueError as e:
        print(f"Caught: {e}")
        print("Other tasks were automatically cancelled!")


# =============================================================================
# 3. COLLECTING RESULTS FROM TASKGROUP
# =============================================================================

async def taskgroup_collect_results():
    """Pattern for collecting all results"""
    
    async def compute(n):
        await asyncio.sleep(random.uniform(0.1, 0.5))
        return n * n
    
    # Store tasks in a list to access results later
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(compute(i)) for i in range(1, 6)]
    
    # All complete here - get results
    results = [t.result() for t in tasks]
    print(f"Results: {results}")


# =============================================================================
# 4. NESTED TASKGROUPS
# =============================================================================

async def nested_taskgroup_example():
    """TaskGroups can be nested for hierarchical structure"""
    
    async def fetch_user(user_id):
        await asyncio.sleep(0.5)
        return {"id": user_id, "name": f"User{user_id}"}
    
    async def fetch_user_posts(user_id):
        await asyncio.sleep(0.3)
        return [{"id": i, "user_id": user_id} for i in range(3)]
    
    async def fetch_user_comments(user_id):
        await asyncio.sleep(0.2)
        return [{"id": i, "user_id": user_id} for i in range(2)]
    
    async def fetch_user_data(user_id):
        """Nested group: fetch user + their posts and comments"""
        async with asyncio.TaskGroup() as tg:
            user_task = tg.create_task(fetch_user(user_id))
            posts_task = tg.create_task(fetch_user_posts(user_id))
            comments_task = tg.create_task(fetch_user_comments(user_id))
        
        return {
            "user": user_task.result(),
            "posts": posts_task.result(),
            "comments": comments_task.result()
        }
    
    # Top-level group: fetch multiple users concurrently
    start = asyncio.get_event_loop().time()
    async with asyncio.TaskGroup() as tg:
        user_data_tasks = [
            tg.create_task(fetch_user_data(i)) 
            for i in range(1, 4)
        ]
    
    elapsed = asyncio.get_event_loop().time() - start
    print(f"Fetched data for {len(user_data_tasks)} users in {elapsed:.2f}s")
    for task in user_data_tasks:
        data = task.result()
        print(f"  {data['user']['name']}: {len(data['posts'])} posts, {len(data['comments'])} comments")


# =============================================================================
# 5. TASKGROUP WITH TIMEOUT
# =============================================================================

async def taskgroup_with_timeout():
    """Combine TaskGroup with timeout"""
    
    async def slow_task(n):
        await asyncio.sleep(n)
        return f"Completed in {n}s"
    
    try:
        async with asyncio.timeout(1.0):  # Python 3.11+
            async with asyncio.TaskGroup() as tg:
                tg.create_task(slow_task(0.5))  # Will complete
                tg.create_task(slow_task(2.0))  # Will be cancelled
    except asyncio.TimeoutError:
        print("Timeout! All tasks were cancelled")


# =============================================================================
# 6. PRE-PYTHON 3.11: MANUAL STRUCTURED CONCURRENCY
# =============================================================================

async def manual_structured_concurrency():
    """How to achieve similar structure before 3.11"""
    
    async def task(name):
        await asyncio.sleep(random.uniform(0.1, 0.5))
        return f"{name} done"
    
    # Manual approach: gather with return_exceptions
    tasks = [asyncio.create_task(task(f"Task-{i}")) for i in range(5)]
    
    try:
        results = await asyncio.gather(*tasks)
        print(f"All succeeded: {results}")
    except Exception as e:
        # Cancel remaining on error
        for t in tasks:
            if not t.done():
                t.cancel()
        # Wait for cancellations
        await asyncio.gather(*tasks, return_exceptions=True)
        print(f"Error occurred: {e}")


# =============================================================================
# 7. TASKGROUP VS GATHER COMPARISON
# =============================================================================

async def taskgroup_vs_gather():
    """Key differences between TaskGroup and gather"""
    
    async def failing_task():
        await asyncio.sleep(0.1)
        raise ValueError("Failed!")
    
    async def slow_task():
        await asyncio.sleep(1)
        return "Slow result"
    
    # gather with return_exceptions=True (old way)
    print("gather with return_exceptions=True:")
    results = await asyncio.gather(
        failing_task(),
        slow_task(),
        return_exceptions=True
    )
    print(f"  Results: {results}")  # Both complete, error is returned
    
    # TaskGroup (new way)
    print("\nTaskGroup:")
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(failing_task())
            tg.create_task(slow_task())
    except ValueError as e:
        print(f"  Caught: {e}")
        print(f"  slow_task was CANCELLED (didn't complete)")


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON STRUCTURED CONCURRENCY
======================================

Python 3.11+ (TaskGroup):
```python
async with asyncio.TaskGroup() as tg:
    t1 = tg.create_task(fetch_user())
    t2 = tg.create_task(fetch_posts())
# Both guaranteed complete here
```

Java 21+ (StructuredTaskScope):
```java
try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
    Subtask<User> user = scope.fork(() -> fetchUser());
    Subtask<List<Post>> posts = scope.fork(() -> fetchPosts());
    
    scope.join();           // Wait for all
    scope.throwIfFailed();  // Propagate errors
    
    // Both guaranteed complete here
    User u = user.get();
    List<Post> p = posts.get();
}
```

Key Similarities:
- Both ensure all tasks complete before continuing
- Both cancel remaining tasks on failure
- Both support nesting
- Both integrate with try-with/async-with for cleanup

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python TaskGroup   │ Java StructuredTS  │
├─────────────────────┼────────────────────┼────────────────────┤
│ Version             │ 3.11+              │ 21+ (preview)      │
│ Failure policy      │ Cancel all         │ Configurable       │
│                     │                    │ (ShutdownOnFailure │
│                     │                    │  ShutdownOnSuccess)│
│ Return values       │ Access via tasks   │ Subtask.get()      │
│ Exception type      │ First exception    │ FailedException    │
│ Shutdown trigger    │ Any failure        │ Configurable       │
└─────────────────────┴────────────────────┴────────────────────┘
"""


async def main():
    print("=" * 60)
    print("BASIC TASKGROUP EXAMPLE")
    print("=" * 60)
    await basic_taskgroup_example()
    
    print("\n" + "=" * 60)
    print("TASKGROUP ERROR HANDLING")
    print("=" * 60)
    await taskgroup_error_handling()
    
    print("\n" + "=" * 60)
    print("TASKGROUP COLLECT RESULTS")
    print("=" * 60)
    await taskgroup_collect_results()
    
    print("\n" + "=" * 60)
    print("NESTED TASKGROUP EXAMPLE")
    print("=" * 60)
    await nested_taskgroup_example()
    
    print("\n" + "=" * 60)
    print("TASKGROUP WITH TIMEOUT")
    print("=" * 60)
    await taskgroup_with_timeout()
    
    print("\n" + "=" * 60)
    print("MANUAL STRUCTURED CONCURRENCY (pre-3.11)")
    print("=" * 60)
    await manual_structured_concurrency()
    
    print("\n" + "=" * 60)
    print("TASKGROUP VS GATHER")
    print("=" * 60)
    await taskgroup_vs_gather()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Future {#future}

```python
"""
FUTURE
======
A Future represents a result that may not be available yet.
Two different Future types in Python!
"""

import asyncio
import concurrent.futures
import time
from threading import Thread


# =============================================================================
# 1. CONCURRENT.FUTURES.FUTURE (Thread/Process Pools)
# =============================================================================

def concurrent_future_example():
    """Future from ThreadPoolExecutor/ProcessPoolExecutor"""
    
    def compute(n):
        time.sleep(1)  # Simulate work
        return n * n
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        # Submit returns a Future
        future1 = executor.submit(compute, 10)
        future2 = executor.submit(compute, 20)
        future3 = executor.submit(compute, 30)
        
        print("Futures created, checking status...")
        print(f"future1 done: {future1.done()}")
        print(f"future2 done: {future2.done()}")
        
        # Blocking wait for result
        result1 = future1.result()  # Blocks until ready
        print(f"future1 result: {result1}")
        
        # Wait with timeout
        try:
            result2 = future2.result(timeout=0.5)
        except concurrent.futures.TimeoutError:
            print("future2 not ready yet (timeout)")
        
        # Wait for all futures
        concurrent.futures.wait([future2, future3])
        print(f"future2 result: {future2.result()}")
        print(f"future3 result: {future3.result()}")


# =============================================================================
# 2. ASYNCIO.FUTURE (Event Loop Futures)
# =============================================================================

async def asyncio_future_example():
    """Future from asyncio - lower level than Task"""
    
    # Create a Future manually (usually you get them from APIs)
    future = asyncio.Future()
    
    async def set_future_value():
        await asyncio.sleep(1)
        future.set_result("Future value set!")
    
    # Start the setter
    asyncio.create_task(set_future_value())
    
    # Await the future
    result = await future
    print(f"Got: {result}")
    
    # Future states
    print(f"Done: {future.done()}")
    print(f"Cancelled: {future.cancelled()}")
    
    # Set exception on future
    future2 = asyncio.Future()
    future2.set_exception(ValueError("Something went wrong"))
    
    try:
        await future2
    except ValueError as e:
        print(f"Caught exception from future: {e}")


# =============================================================================
# 3. FUTURE CALLBACKS
# =============================================================================

def future_callbacks_example():
    """Adding callbacks to futures"""
    
    results = []
    
    def on_complete(future):
        """Called when future completes (success or failure)"""
        try:
            result = future.result()
            results.append(("success", result))
            print(f"Callback: Success! Got {result}")
        except Exception as e:
            results.append(("error", str(e)))
            print(f"Callback: Error! {e}")
    
    with concurrent.futures.ThreadPoolExecutor() as executor:
        # Success case
        f1 = executor.submit(lambda: 42)
        f1.add_done_callback(on_complete)
        
        # Failure case
        f2 = executor.submit(lambda: 1/0)
        f2.add_done_callback(on_complete)
        
        # Wait for callbacks to run
        concurrent.futures.wait([f1, f2])
    
    print(f"All results: {results}")


# =============================================================================
# 4. CONVERTING BETWEEN FUTURE TYPES
# =============================================================================

async def future_conversion_example():
    """Converting between asyncio.Future and concurrent.futures.Future"""
    
    # asyncio.Future from concurrent.futures.Future
    loop = asyncio.get_running_loop()
    
    def blocking_work():
        time.sleep(1)
        return "From thread"
    
    with concurrent.futures.ThreadPoolExecutor() as pool:
        # Wrap thread future as asyncio future
        thread_future = pool.submit(blocking_work)
        async_future = asyncio.wrap_future(thread_future, loop=loop)
        
        result = await async_future
        print(f"Wrapped thread future: {result}")
    
    # concurrent.futures.Future from asyncio.Future
    async def async_work():
        await asyncio.sleep(1)
        return "From async"
    
    # Run async in executor and get thread future
    with concurrent.futures.ThreadPoolExecutor() as pool:
        # This creates a thread that runs the event loop
        thread_future = asyncio.run_coroutine_threadsafe(
            async_work(), 
            loop
        )
        result = thread_future.result()
        print(f"Thread-safe async result: {result}")


# =============================================================================
# 5. FUTURE PATTERNS
# =============================================================================

async def future_patterns_example():
    """Common patterns with futures"""
    
    # Pattern 1: Future with timeout
    async def slow_operation():
        await asyncio.sleep(5)
        return "Done"
    
    try:
        future = asyncio.ensure_future(slow_operation())
        result = await asyncio.wait_for(future, timeout=1.0)
    except asyncio.TimeoutError:
        print("Pattern 1: Timed out!")
    
    # Pattern 2: Future race (first to complete wins)
    async def fast():
        await asyncio.sleep(0.1)
        return "fast"
    
    async def slow():
        await asyncio.sleep(1)
        return "slow"
    
    done, pending = await asyncio.wait(
        [asyncio.ensure_future(fast()), asyncio.ensure_future(slow())],
        return_when=asyncio.FIRST_COMPLETED
    )
    
    winner = done.pop()
    print(f"Pattern 2: Winner = {winner.result()}")
    
    # Cancel the loser
    for task in pending:
        task.cancel()
    
    # Pattern 3: Chain futures (not built-in, manual)
    async def step1():
        await asyncio.sleep(0.1)
        return 10
    
    async def step2(value):
        await asyncio.sleep(0.1)
        return value * 2
    
    async def step3(value):
        await asyncio.sleep(0.1)
        return value + 5
    
    # Manual chaining
    result1 = await step1()
    result2 = await step2(result1)
    result3 = await step3(result2)
    print(f"Pattern 3: Chain result = {result3}")  # (10 * 2) + 5 = 25


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON FUTURE
======================

Python concurrent.futures.Future:
```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor() as executor:
    future = executor.submit(lambda: compute())
    result = future.result()  # Blocking
    future.add_done_callback(lambda f: print(f.result()))
```

Java Future (basic):
```java
ExecutorService executor = Executors.newFixedThreadPool(4);
Future<Integer> future = executor.submit(() -> compute());
int result = future.get();  // Blocking
// No callbacks on basic Future!
```

Java CompletableFuture (rich):
```java
CompletableFuture<Integer> future = CompletableFuture
    .supplyAsync(() -> compute())
    .thenApply(x -> x * 2)
    .thenAccept(x -> System.out.println(x))
    .exceptionally(ex -> {
        System.err.println(ex);
        return null;
    });
future.join();  // Wait
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python Future      │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ Callbacks           │ add_done_callback  │ CompletableFuture  │
│ Chaining            │ Manual             │ thenApply/thenCompose │
│ Error handling      │ In callback        │ exceptionally()    │
│ Combining           │ gather/wait        │ thenCombine/allOf  │
│ Timeout             │ result(timeout=)   │ get(timeout, unit) │
│ Two types           │ Yes (asyncio vs    │ CompletableFuture  │
│                     │  concurrent.futures│  unified           │
└─────────────────────┴────────────────────┴────────────────────┘

CRITICAL: Python has TWO different Future classes!
- asyncio.Future: For event loop
- concurrent.futures.Future: For thread/process pools
They are NOT interchangeable without wrapping!
"""


async def main():
    print("=" * 60)
    print("CONCURRENT.FUTURES FUTURE")
    print("=" * 60)
    concurrent_future_example()
    
    print("\n" + "=" * 60)
    print("ASYNCIO.FUTURE")
    print("=" * 60)
    await asyncio_future_example()
    
    print("\n" + "=" * 60)
    print("FUTURE CALLBACKS")
    print("=" * 60)
    future_callbacks_example()
    
    print("\n" + "=" * 60)
    print("FUTURE CONVERSION")
    print("=" * 60)
    await future_conversion_example()
    
    print("\n" + "=" * 60)
    print("FUTURE PATTERNS")
    print("=" * 60)
    await future_patterns_example()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Executor {#executor}

```python
"""
EXECUTOR
========
High-level interface for running callables asynchronously.
Part of concurrent.futures module.
"""

import concurrent.futures
import time
import random
import asyncio
from threading import current_thread


# =============================================================================
# 1. THREADPOOLEXECUTOR BASICS
# =============================================================================

def threadpool_basics():
    """Basic ThreadPoolExecutor usage"""
    
    def work(item):
        print(f"[{current_thread().name}] Processing {item}")
        time.sleep(random.uniform(0.1, 0.5))
        return item * item
    
    # Using context manager (auto-shutdown)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        # Submit single task
        future = executor.submit(work, 10)
        print(f"Single submit: {future.result()}")
        
        # Submit multiple tasks
        futures = [executor.submit(work, i) for i in range(5)]
        
        # Wait and get results
        for future in concurrent.futures.as_completed(futures):
            print(f"Completed: {future.result()}")
    
    print("Executor shutdown complete")


# =============================================================================
# 2. EXECUTOR MAP
# =============================================================================

def executor_map_example():
    """map() - simpler interface for bulk operations"""
    
    def process(url):
        time.sleep(random.uniform(0.1, 0.3))
        return f"Response from {url}"
    
    urls = [f"https://api.example.com/{i}" for i in range(10)]
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        # map returns results in ORDER of submission
        results = list(executor.map(process, urls))
        
        for url, result in zip(urls, results):
            print(f"{url} -> {result}")


# =============================================================================
# 3. PROCESSPOOLEXECUTOR
# =============================================================================

def processpool_example():
    """ProcessPoolExecutor for CPU-bound work"""
    
    def cpu_intensive(n):
        """Heavy computation"""
        return sum(i ** 2 for i in range(n))
    
    numbers = [10_000_000, 20_000_000, 30_000_000, 40_000_000]
    
    # Compare: Sequential vs ThreadPool vs ProcessPool
    start = time.time()
    results_seq = [cpu_intensive(n) for n in numbers]
    seq_time = time.time() - start
    
    start = time.time()
    with concurrent.futures.ThreadPoolExecutor(4) as executor:
        results_thread = list(executor.map(cpu_intensive, numbers))
    thread_time = time.time() - start
    
    start = time.time()
    with concurrent.futures.ProcessPoolExecutor(4) as executor:
        results_process = list(executor.map(cpu_intensive, numbers))
    process_time = time.time() - start
    
    print(f"Sequential:  {seq_time:.2f}s")
    print(f"ThreadPool:  {thread_time:.2f}s ({seq_time/thread_time:.2f}x) ← GIL blocks!")
    print(f"ProcessPool: {process_time:.2f}s ({seq_time/process_time:.2f}x) ← True parallel!")
    
    assert results_seq == results_thread == results_process


# =============================================================================
# 4. HANDLING EXCEPTIONS IN EXECUTORS
# =============================================================================

def executor_exception_handling():
    """Proper exception handling with executors"""
    
    def may_fail(n):
        if n == 3:
            raise ValueError("I don't like 3!")
        return n * n
    
    with concurrent.futures.ThreadPoolExecutor(3) as executor:
        futures = {executor.submit(may_fail, i): i for i in range(5)}
        
        for future in concurrent.futures.as_completed(futures):
            n = futures[future]
            try:
                result = future.result()
                print(f"Input {n}: Result {result}")
            except ValueError as e:
                print(f"Input {n}: Error - {e}")


# =============================================================================
# 5. EXECUTOR WITH CALLBACKS
# =============================================================================

def executor_callbacks_example():
    """Adding callbacks to executor futures"""
    
    def work(n):
        time.sleep(0.5)
        if n == 2:
            raise ValueError("Failed!")
        return n * n
    
    def success_callback(future):
        try:
            print(f"Success: {future.result()}")
        except Exception as e:
            print(f"Failure in callback: {e}")
    
    def error_callback(future):
        print(f"Error callback: {future.exception()}")
    
    with concurrent.futures.ThreadPoolExecutor(3) as executor:
        futures = []
        for i in range(4):
            future = executor.submit(work, i)
            future.add_done_callback(success_callback)
            # Note: No separate error_callback in Python like Java!
            # Handle errors in the success callback
            futures.append(future)
        
        concurrent.futures.wait(futures)


# =============================================================================
# 6. SHUTDOWN BEHAVIOR
# =============================================================================

def shutdown_behavior_example():
    """Understanding executor shutdown"""
    
    def long_work(n):
        for i in range(5):
            print(f"  Work {n}: step {i}")
            time.sleep(0.5)
        return n
    
    executor = concurrent.futures.ThreadPoolExecutor(3)
    
    # Submit work
    futures = [executor.submit(long_work, i) for i in range(3)]
    
    # Initiate shutdown (no new tasks accepted)
    executor.shutdown(wait=False)  # Don't wait for completion
    print("Shutdown initiated (non-blocking)")
    
    # Can still get results
    for future in futures:
        print(f"Result: {future.result()}")
    
    print("All done")
    
    # After shutdown, can't submit new tasks
    try:
        executor.submit(long_work, 99)
    except RuntimeError as e:
        print(f"Expected error: {e}")


# =============================================================================
# 7. EXECUTOR WITH ASYNCIO
# =============================================================================

async def executor_with_asyncio():
    """Using executor from async code for blocking operations"""
    
    def blocking_io(url):
        """Simulates blocking IO (like requests.get)"""
        time.sleep(1)
        return f"Data from {url}"
    
    loop = asyncio.get_running_loop()
    urls = [f"https://api.example.com/{i}" for i in range(5)]
    
    # Run blocking function in thread pool from async code
    start = time.time()
    
    # Method 1: loop.run_in_executor
    tasks = [
        loop.run_in_executor(None, blocking_io, url)  # None = default pool
        for url in urls
    ]
    results = await asyncio.gather(*tasks)
    
    print(f"run_in_executor: {time.time() - start:.2f}s")
    print(f"Results: {results}")
    
    # Method 2: Custom executor
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        start = time.time()
        tasks = [
            loop.run_in_executor(pool, blocking_io, url)
            for url in urls
        ]
        results = await asyncio.gather(*tasks)
        print(f"Custom pool: {time.time() - start:.2f}s")


# =============================================================================
# 8. ADVANCED: CUSTOM EXECUTOR
# =============================================================================

class LoggingExecutor(concurrent.futures.ThreadPoolExecutor):
    """Custom executor that logs all submissions and completions"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.submitted = 0
        self.completed = 0
        
    def submit(self, fn, *args, **kwargs):
        self.submitted += 1
        future = super().submit(fn, *args, **kwargs)
        future.add_done_callback(self._on_complete)
        print(f"[Executor] Submitted task #{self.submitted}")
        return future
    
    def _on_complete(self, future):
        self.completed += 1
        try:
            result = future.result()
            print(f"[Executor] Task #{self.completed} completed: {result}")
        except Exception as e:
            print(f"[Executor] Task #{self.completed} failed: {e}")


def custom_executor_example():
    with LoggingExecutor(max_workers=2) as executor:
        futures = [executor.submit(lambda x: x*x, i) for i in range(5)]
        concurrent.futures.wait(futures)
    
    print("Custom executor example complete")


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON EXECUTOR
========================

Python:
```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=4) as executor:
    future = executor.submit(my_function, arg1, arg2)
    result = future.result()
    
    # Or with map
    results = list(executor.map(my_function, items))
```

Java:
```java
ExecutorService executor = Executors.newFixedThreadPool(4);

// Submit
Future<Integer> future = executor.submit(() -> myFunction(arg1, arg2));
int result = future.get();

// Or with invokeAll
List<Callable<Integer>> tasks = ...;
List<Future<Integer>> futures = executor.invokeAll(tasks);

executor.shutdown();
```

Java 8+ Streams (simpler):
```java
items.parallelStream()
     .map(this::myFunction)
     .collect(Collectors.toList());
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ Creation            │ ThreadPoolExecutor │ Executors.newXXX   │
│ Context manager     │ YES (with statement)│ NO (manual shut)  │
│ Map function        │ executor.map()     │ No direct equiv    │
│ Process pool        │ ProcessPoolExecutor│ No built-in        │
│ Default pool        │ None (create own)  │ ForkJoinPool.common│
│ Shutdown            │ with/auto          │ shutdown()/await   │
│ Exception in map    │ Re-raised on iter  │ Wrapped in ExecutionException │
└─────────────────────┴────────────────────┴────────────────────┘
"""


async def main():
    print("=" * 60)
    print("THREADPOOL BASICS")
    print("=" * 60)
    threadpool_basics()
    
    print("\n" + "=" * 60)
    print("EXECUTOR MAP")
    print("=" * 60)
    executor_map_example()
    
    print("\n" + "=" * 60)
    print("PROCESSPOOL EXAMPLE")
    print("=" * 60)
    processpool_example()
    
    print("\n" + "=" * 60)
    print("EXECUTOR EXCEPTION HANDLING")
    print("=" * 60)
    executor_exception_handling()
    
    print("\n" + "=" * 60)
    print("EXECUTOR CALLBACKS")
    print("=" * 60)
    executor_callbacks_example()
    
    print("\n" + "=" * 60)
    print("SHUTDOWN BEHAVIOR")
    print("=" * 60)
    shutdown_behavior_example()
    
    print("\n" + "=" * 60)
    print("EXECUTOR WITH ASYNCIO")
    print("=" * 60)
    await executor_with_asyncio()
    
    print("\n" + "=" * 60)
    print("CUSTOM EXECUTOR")
    print("=" * 60)
    custom_executor_example()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Locks {#locks}

```python
"""
LOCKS
=====
Synchronization primitives to protect shared resources.
"""

import threading
import asyncio
import time
import multiprocessing
from threading import Lock, RLock, Event, Condition


# =============================================================================
# 1. BASIC LOCK (threading.Lock)
# =============================================================================

def basic_lock_example():
    """Lock prevents race conditions"""
    
    counter = 0
    lock = Lock()
    
    def increment():
        nonlocal counter
        for _ in range(100000):
            # Without lock: race condition!
            # counter += 1  # This is NOT atomic!
            
            # With lock: safe
            with lock:
                counter += 1
    
    threads = [threading.Thread(target=increment) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    
    print(f"Counter (expected 500000): {counter}")


# =============================================================================
# 2. LOCK METHODS
# =============================================================================

def lock_methods_example():
    """All Lock methods"""
    
    lock = Lock()
    
    print(f"Initial locked: {lock.locked()}")
    
    # Acquire (blocking)
    lock.acquire()
    print(f"After acquire: {lock.locked()}")
    
    # Try to acquire again (non-blocking)
    result = lock.acquire(blocking=False)
    print(f"Second acquire (non-blocking): {result}")  # False
    
    # Try with timeout
    result = lock.acquire(timeout=0.1)
    print(f"Second acquire (timeout): {result}")  # False
    
    # Release
    lock.release()
    print(f"After release: {lock.locked()}")
    
    # Using context manager (recommended)
    with lock:
        print(f"In context: {lock.locked()}")
    print(f"After context: {lock.locked()}")


# =============================================================================
# 3. REENTRANT LOCK (RLock)
# =============================================================================

def rlock_example():
    """RLock can be acquired multiple times by same thread"""
    
    lock = Lock()
    rlock = RLock()
    
    def demonstrate_deadlock():
        """This would deadlock with Lock"""
        with lock:
            print("  First acquisition")
            with lock:  # DEADLOCK with Lock, OK with RLock
                print("  Second acquisition")
    
    def demonstrate_rlock():
        """This works with RLock"""
        with rlock:
            print("  First acquisition")
            with rlock:  # Same thread can re-acquire
                print("  Second acquisition")
                with rlock:  # And again
                    print("  Third acquisition")
    
    print("RLock demonstration:")
    demonstrate_rlock()
    
    # RLock tracks acquisition count
    rlock.acquire()
    rlock.acquire()
    print(f"RLock locked: {rlock._is_owned()}")
    rlock.release()
    rlock.release()
    print(f"RLock locked after releases: {rlock._is_owned()}")


# =============================================================================
# 4. ASYNCIO LOCK
# =============================================================================

async def asyncio_lock_example():
    """Lock for asyncio coroutines"""
    
    lock = asyncio.Lock()
    shared_resource = []
    
    async def worker(worker_id):
        async with lock:  # Must use async with
            print(f"Worker {worker_id} acquired lock")
            shared_resource.append(worker_id)
            await asyncio.sleep(0.5)  # Simulate work
            print(f"Worker {worker_id} releasing lock")
    
    await asyncio.gather(
        worker(1),
        worker(2),
        worker(3)
    )
    print(f"Resource: {shared_resource}")


# =============================================================================
# 5. MULTIPROCESSING LOCK
# =============================================================================

def multiprocessing_lock_example():
    """Lock for processes (must be passed as argument)"""
    
    def worker(counter, lock, iterations):
        for _ in range(iterations):
            with lock:
                counter.value += 1
    
    counter = multiprocessing.Value('i', 0)
    lock = multiprocessing.Lock()
    
    processes = [
        multiprocessing.Process(target=worker, args=(counter, lock, 100000))
        for _ in range(5)
    ]
    
    for p in processes:
        p.start()
    for p in processes:
        p.join()
    
    print(f"Counter (expected 500000): {counter.value}")


# =============================================================================
# 6. DEADLOCK EXAMPLE AND PREVENTION
# =============================================================================

def deadlock_example():
    """How deadlocks happen and how to avoid them"""
    
    lock_a = Lock()
    lock_b = Lock()
    
    def task1():
        with lock_a:
            print("Task 1: Got lock A")
            time.sleep(0.1)
            with lock_b:  # Waiting for B
                print("Task 1: Got lock B")
    
    def task2():
        with lock_b:  # Gets B first
            print("Task 2: Got lock B")
            time.sleep(0.1)
            with lock_a:  # Waiting for A - DEADLOCK!
                print("Task 2: Got lock A")
    
    # DON'T RUN THIS - it will deadlock!
    # t1 = threading.Thread(target=task1)
    # t2 = threading.Thread(target=task2)
    # t1.start()
    # t2.start()
    # t1.join()
    # t2.join()
    
    print("Deadlock example NOT run (would hang)")
    print("Solutions:")
    print("  1. Always acquire locks in same order")
    print("  2. Use timeout when acquiring")
    print("  3. Use RLock with care")
    print("  4. Use higher-level abstractions (Queue)")


# =============================================================================
# 7. LOCK WITH TIMEOUT
# =============================================================================

def lock_timeout_example():
    """Acquiring lock with timeout"""
    
    lock = Lock()
    
    def hold_lock():
        with lock:
            print("Holder: Acquired lock, holding for 2s")
            time.sleep(2)
            print("Holder: Releasing lock")
    
    def try_acquire():
        print("Waiter: Trying to acquire lock...")
        acquired = lock.acquire(timeout=1.0)
        if acquired:
            try:
                print("Waiter: Got lock!")
            finally:
                lock.release()
        else:
            print("Waiter: Timeout - couldn't acquire lock!")
    
    holder = threading.Thread(target=hold_lock)
    waiter = threading.Thread(target=try_acquire)
    
    holder.start()
    time.sleep(0.1)  # Let holder get lock first
    waiter.start()
    
    holder.join()
    waiter.join()


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON LOCKS
====================

Python:
```python
from threading import Lock, RLock

lock = Lock()
with lock:
    # Critical section
    pass
```

Java (synchronized):
```java
synchronized (lock) {
    // Critical section
}
```

Java (ReentrantLock - more features):
```java
ReentrantLock lock = new ReentrantLock();
lock.lock();
try {
    // Critical section
} finally {
    lock.unlock();
}

// With tryLock
if (lock.tryLock(1, TimeUnit.SECONDS)) {
    try {
        // Critical section
    } finally {
        lock.unlock();
    }
}
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ Basic lock          │ Lock               │ synchronized       │
│ Reentrant           │ RLock              │ ReentrantLock      │
│ Read/Write lock     │ No built-in        │ ReentrantRWLock    │
│ Try lock            │ acquire(blocking=) │ tryLock()          │
│ Timeout             │ acquire(timeout=)  │ tryLock(timeout)   │
│ Fairness            │ No                 │ ReentrantLock(true)│
│ Condition variables │ Condition          │ Condition/await    │
│ Async lock          │ asyncio.Lock       │ No direct equiv    │
│ Lock debugging      │ _is_owned()        │ getHoldCount()     │
└─────────────────────┴────────────────────┴────────────────────┘
"""


async def main():
    print("=" * 60)
    print("BASIC LOCK")
    print("=" * 60)
    basic_lock_example()
    
    print("\n" + "=" * 60)
    print("LOCK METHODS")
    print("=" * 60)
    lock_methods_example()
    
    print("\n" + "=" * 60)
    print("RLOCK")
    print("=" * 60)
    rlock_example()
    
    print("\n" + "=" * 60)
    print("ASYNCIO LOCK")
    print("=" * 60)
    await asyncio_lock_example()
    
    print("\n" + "=" * 60)
    print("MULTIPROCESSING LOCK")
    print("=" * 60)
    multiprocessing_lock_example()
    
    print("\n" + "=" * 60)
    print("DEADLOCK EXAMPLE")
    print("=" * 60)
    deadlock_example()
    
    print("\n" + "=" * 60)
    print("LOCK WITH TIMEOUT")
    print("=" * 60)
    lock_timeout_example()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Semaphores {#semaphores}

```python
"""
SEMAPHORES
==========
Control access to a limited resource.
A semaphore has an internal counter that decrements on acquire, increments on release.
"""

import threading
import asyncio
import time
import random


# =============================================================================
# 1. BASIC SEMAPHORE
# =============================================================================

def basic_semaphore_example():
    """Limit concurrent access to a resource"""
    
    # Only 3 threads can access at once
    semaphore = threading.Semaphore(3)
    
    def worker(worker_id):
        print(f"Worker {worker_id}: Waiting to acquire...")
        with semaphore:
            print(f"Worker {worker_id}: ACQUIRED (active: {3 - semaphore._value})")
            time.sleep(random.uniform(0.5, 1.5))
            print(f"Worker {worker_id}: RELEASING")
        print(f"Worker {worker_id}: Done")
    
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


# =============================================================================
# 2. BOUNDED SEMAPHORE
# =============================================================================

def bounded_semaphore_example():
    """BoundedSemaphore prevents release() being called too many times"""
    
    # Regular Semaphore: Can be released more than acquired (bad!)
    regular = threading.Semaphore(1)
    regular.acquire()
    regular.release()
    regular.release()  # Counter goes to 2! Bug!
    print(f"Regular semaphore after extra release: value={regular._value}")
    
    # BoundedSemaphore: Raises error on extra release
    bounded = threading.BoundedSemaphore(1)
    bounded.acquire()
    bounded.release()
    try:
        bounded.release()  # ValueError!
    except ValueError as e:
        print(f"Bounded semaphore caught error: {e}")


# =============================================================================
# 3. PRACTICAL EXAMPLE: CONNECTION POOL
# =============================================================================

def connection_pool_example():
    """Simulate a database connection pool with semaphores"""
    
    MAX_CONNECTIONS = 3
    semaphore = threading.Semaphore(MAX_CONNECTIONS)
    active_connections = 0
    lock = threading.Lock()
    
    def query_database(query_id):
        nonlocal active_connections
        
        # Wait for available connection
        semaphore.acquire()
        
        with lock:
            active_connections += 1
            print(f"Query {query_id}: Started (active: {active_connections})")
        
        try:
            # Simulate database query
            time.sleep(random.uniform(0.5, 2))
            print(f"Query {query_id}: Completed")
        finally:
            with lock:
                active_connections -= 1
            semaphore.release()
    
    queries = [threading.Thread(target=query_database, args=(i,)) for i in range(10)]
    for q in queries:
        q.start()
    for q in queries:
        q.join()
    
    print("All queries completed")


# =============================================================================
# 4. ASYNCIO SEMAPHORE
# =============================================================================

async def asyncio_semaphore_example():
    """Semaphore for asyncio (rate limiting)"""
    
    # Limit to 3 concurrent requests
    semaphore = asyncio.Semaphore(3)
    
    async def fetch_url(url):
        async with semaphore:
            print(f"Fetching {url}...")
            await asyncio.sleep(random.uniform(0.5, 1.5))
            print(f"Done: {url}")
            return f"Data from {url}"
    
    urls = [f"https://api.example.com/{i}" for i in range(10)]
    results = await asyncio.gather(*[fetch_url(url) for url in urls])
    print(f"Fetched {len(results)} URLs")


# =============================================================================
# 5. RATE LIMITING WITH SEMAPHORE
# =============================================================================

async def rate_limiting_example():
    """Use semaphore + sleep for rate limiting"""
    
    REQUESTS_PER_SECOND = 2
    semaphore = asyncio.Semaphore(REQUESTS_PER_SECOND)
    
    async def rate_limited_request(request_id):
        async with semaphore:
            print(f"Request {request_id} at {time.strftime('%H:%M:%S')}")
            await asyncio.sleep(1)  # Hold semaphore for 1 second
            return f"Response {request_id}"
    
    # This limits to ~2 requests per second
    tasks = [rate_limited_request(i) for i in range(10)]
    results = await asyncio.gather(*tasks)
    print(f"Completed {len(results)} requests")


# =============================================================================
# 6. SEMAPHORE AS SIGNAL (Binary Semaphore)
# =============================================================================

def binary_semaphore_example():
    """Semaphore(1) acts like a lock but with different semantics"""
    
    # Binary semaphore - can be released by different thread
    semaphore = threading.Semaphore(1)
    
    def producer():
        time.sleep(1)
        print("Producer: Signaling...")
        semaphore.release()  # Signal
    
    def consumer():
        print("Consumer: Waiting for signal...")
        semaphore.acquire()  # Wait
        print("Consumer: Got signal!")
    
    # Start consumer first (will block)
    consumer_thread = threading.Thread(target=consumer)
    consumer_thread.start()
    
    # Then start producer
    producer_thread = threading.Thread(target=producer)
    producer_thread.start()
    
    consumer_thread.join()
    producer_thread.join()


# =============================================================================
# 7. SEMAPHORE WITH TIMEOUT
# =============================================================================

def semaphore_timeout_example():
    """Acquire semaphore with timeout"""
    
    semaphore = threading.Semaphore(1)
    
    # Fill the semaphore
    semaphore.acquire()
    
    # Try to acquire with timeout
    acquired = semaphore.acquire(timeout=1.0)
    if acquired:
        print("Acquired!")
        semaphore.release()
    else:
        print("Timeout - couldn't acquire")


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON SEMAPHORES
==========================

Python:
```python
from threading import Semaphore

semaphore = Semaphore(3)  # 3 permits
with semaphore:
    # Access resource
    pass
```

Java:
```java
Semaphore semaphore = new Semaphore(3);  // 3 permits
try {
    semaphore.acquire();
    // Access resource
} finally {
    semaphore.release();
}

// Or with tryAcquire
if (semaphore.tryAcquire(1, TimeUnit.SECONDS)) {
    try {
        // Access resource
    } finally {
        semaphore.release();
    }
}
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ Basic semaphore     │ Semaphore(n)       │ new Semaphore(n)   │
│ Bounded             │ BoundedSemaphore   │ No (manual check)  │
│ Try acquire         │ acquire(blocking=) │ tryAcquire()       │
│ Timeout             │ acquire(timeout=)  │ tryAcquire(timeout)│
│ Available permits   │ _value             │ availablePermits() │
│ Fairness            │ No                 │ Semaphore(n, true) │
│ Drain permits       │ No                 │ drainPermits()     │
│ Reduce permits      │ No                 │ reducePermits()    │
│ Async version       │ asyncio.Semaphore  │ No direct equiv    │
└─────────────────────┴────────────────────┴────────────────────┘
"""


async def main():
    print("=" * 60)
    print("BASIC SEMAPHORE")
    print("=" * 60)
    basic_semaphore_example()
    
    print("\n" + "=" * 60)
    print("BOUNDED SEMAPHORE")
    print("=" * 60)
    bounded_semaphore_example()
    
    print("\n" + "=" * 60)
    print("CONNECTION POOL EXAMPLE")
    print("=" * 60)
    connection_pool_example()
    
    print("\n" + "=" * 60)
    print("ASYNCIO SEMAPHORE")
    print("=" * 60)
    await asyncio_semaphore_example()
    
    print("\n" + "=" * 60)
    print("RATE LIMITING")
    print("=" * 60)
    await rate_limiting_example()
    
    print("\n" + "=" * 60)
    print("BINARY SEMAPHORE")
    print("=" * 60)
    binary_semaphore_example()
    
    print("\n" + "=" * 60)
    print("SEMAPHORE TIMEOUT")
    print("=" * 60)
    semaphore_timeout_example()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Queues {#queues}

```python
"""
QUEUES
======
Thread-safe and process-safe data structures for producer-consumer patterns.
"""

import threading
import multiprocessing
import asyncio
import time
import random
from queue import Queue, LifoQueue, PriorityQueue
from multiprocessing import Queue as MPQueue, JoinableQueue


# =============================================================================
# 1. BASIC QUEUE (FIFO)
# =============================================================================

def basic_queue_example():
    """Basic thread-safe FIFO queue"""
    
    q = Queue()
    
    # Put items
    for i in range(5):
        q.put(i)
        print(f"Put: {i}")
    
    print(f"Queue size: {q.qsize()}")
    print(f"Is empty: {q.empty()}")
    
    # Get items (FIFO order)
    while not q.empty():
        item = q.get()
        print(f"Got: {item}")
    
    print(f"Is empty now: {q.empty()}")


# =============================================================================
# 2. PRODUCER-CONSUMER PATTERN
# =============================================================================

def producer_consumer_example():
    """Classic producer-consumer with queue"""
    
    queue = Queue(maxsize=10)  # Bounded queue
    produced = []
    consumed = []
    
    def producer(producer_id, items):
        for item in items:
            queue.put(item)  # Blocks if full
            produced.append(item)
            print(f"Producer {producer_id}: Produced {item}")
            time.sleep(random.uniform(0.1, 0.3))
        print(f"Producer {producer_id}: Done")
    
    def consumer(consumer_id):
        while True:
            item = queue.get()  # Blocks if empty
            consumed.append(item)
            print(f"Consumer {consumer_id}: Consumed {item}")
            time.sleep(random.uniform(0.2, 0.5))
            queue.task_done()  # Signal that item is processed
    
    # Start consumers
    consumers = [
        threading.Thread(target=consumer, args=(i,), daemon=True)
        for i in range(2)
    ]
    for c in consumers:
        c.start()
    
    # Start producers
    producers = [
        threading.Thread(target=producer, args=(i, range(i*5, i*5+5)))
        for i in range(2)
    ]
    for p in producers:
        p.start()
    
    # Wait for producers to finish
    for p in producers:
        p.join()
    
    # Wait for all items to be processed
    queue.join()
    
    print(f"\nProduced: {produced}")
    print(f"Consumed: {consumed}")
    print("All items processed!")


# =============================================================================
# 3. LIFO QUEUE (Stack)
# =============================================================================

def lifo_queue_example():
    """Last In, First Out - like a stack"""
    
    q = LifoQueue()
    
    for i in range(5):
        q.put(i)
        print(f"Pushed: {i}")
    
    print("\nPopping (LIFO order):")
    while not q.empty():
        print(f"Popped: {q.get()}")


# =============================================================================
# 4. PRIORITY QUEUE
# =============================================================================

def priority_queue_example():
    """Items come out in priority order (lowest first)"""
    
    q = PriorityQueue()
    
    # Items are tuples: (priority, data)
    tasks = [
        (3, "Low priority task"),
        (1, "High priority task"),
        (2, "Medium priority task"),
        (1, "Another high priority"),  # Same priority, ordered by second element
    ]
    
    for task in tasks:
        q.put(task)
        print(f"Queued: {task}")
    
    print("\nProcessing by priority:")
    while not q.empty():
        print(f"Processed: {q.get()}")


# =============================================================================
# 5. QUEUE WITH TIMEOUTS
# =============================================================================

def queue_timeout_example():
    """Non-blocking queue operations"""
    
    q = Queue()
    
    # Put with timeout (blocks if full)
    small_q = Queue(maxsize=2)
    small_q.put(1)
    small_q.put(2)
    
    try:
        small_q.put(3, timeout=0.5)
    except queue.Full:
        print("Put timeout: Queue is full!")
    
    # Put without blocking
    if not small_q.full():
        small_q.put_nowait(3)
    else:
        print("put_nowait: Queue is full!")
    
    # Get with timeout (blocks if empty)
    try:
        item = q.get(timeout=0.5)
    except queue.Empty:
        print("Get timeout: Queue is empty!")
    
    # Get without blocking
    try:
        item = q.get_nowait()
    except queue.Empty:
        print("get_nowait: Queue is empty!")


# =============================================================================
# 6. MULTIPROCESSING QUEUE
# =============================================================================

def multiprocessing_queue_example():
    """Queue that works across processes"""
    
    def producer(queue):
        for i in range(5):
            queue.put(f"Item {i}")
            print(f"Produced: Item {i}")
        queue.put(None)  # Sentinel
    
    def consumer(queue, consumer_id):
        while True:
            item = queue.get()
            if item is None:
                queue.put(None)  # Pass to next consumer
                break
            print(f"Consumer {consumer_id}: {item}")
    
    q = MPQueue()
    
    consumers = [
        multiprocessing.Process(target=consumer, args=(q, i))
        for i in range(2)
    ]
    producer_p = multiprocessing.Process(target=producer, args=(q,))
    
    for c in consumers:
        c.start()
    producer_p.start()
    
    producer_p.join()
    for c in consumers:
        c.join()


# =============================================================================
# 7. JOINABLE QUEUE
# =============================================================================

def joinable_queue_example():
    """Queue that tracks unfinished tasks"""
    
    q = JoinableQueue()
    
    def worker(worker_id):
        while True:
            item = q.get()
            if item is None:
                q.task_done()
                break
            print(f"Worker {worker_id}: Processing {item}")
            time.sleep(0.5)
            q.task_done()
            print(f"Worker {worker_id}: Done with {item}")
    
    # Start workers
    workers = [
        threading.Thread(target=worker, args=(i,), daemon=True)
        for i in range(3)
    ]
    for w in workers:
        w.start()
    
    # Add work
    for i in range(10):
        q.put(i)
        print(f"Queued: {i}")
    
    # Wait for all work to be done
    print("Waiting for all tasks to complete...")
    q.join()  # Blocks until task_done() called for each item
    print("All tasks completed!")
    
    # Signal workers to exit
    for _ in workers:
        q.put(None)
    for w in workers:
        w.join()


# =============================================================================
# 8. ASYNCIO QUEUE
# =============================================================================

async def asyncio_queue_example():
    """Async queue for coroutines"""
    
    q = asyncio.Queue(maxsize=10)
    
    async def producer():
        for i in range(10):
            await q.put(i)
            print(f"Produced: {i}")
            await asyncio.sleep(0.1)
        print("Producer done")
    
    async def consumer(consumer_id):
        while True:
            try:
                item = await asyncio.wait_for(q.get(), timeout=2.0)
                print(f"Consumer {consumer_id}: Got {item}")
                await asyncio.sleep(0.2)
                q.task_done()
            except asyncio.TimeoutError:
                print(f"Consumer {consumer_id}: Timeout, exiting")
                break
    
    # Start consumers and producer
    producers = [asyncio.create_task(producer())]
    consumers = [asyncio.create_task(consumer(i)) for i in range(3)]
    
    await asyncio.gather(*producers)
    await q.join()  # Wait for all items to be processed
    
    # Cancel consumers
    for c in consumers:
        c.cancel()
    await asyncio.gather(*consumers, return_exceptions=True)


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON QUEUES
=====================

Python:
```python
from queue import Queue

q = Queue(maxsize=10)
q.put(item)        # Blocking
item = q.get()     # Blocking
q.task_done()      # Signal completion
q.join()           # Wait for all tasks
```

Java:
```java
BlockingQueue<String> q = new LinkedBlockingQueue<>(10);

q.put(item);              // Blocking
String item = q.take();   // Blocking
// No task_done equivalent

// Or with offer/poll (non-blocking)
boolean success = q.offer(item);
String item = q.poll();
String item = q.poll(1, TimeUnit.SECONDS);  // Timeout
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ FIFO queue          │ Queue              │ LinkedBlockingQueue │
│ Bounded             │ maxsize=n          │ capacity=n         │
│ LIFO/Stack          │ LifoQueue          │ ArrayDeque (stack) │
│ Priority            │ PriorityQueue      │ PriorityBlockingQ  │
│ Non-blocking put    │ put_nowait()       │ offer()            │
│ Non-blocking get    │ get_nowait()       │ poll()             │
│ Timeout put         │ put(timeout=)      │ offer(timeout)     │
│ Timeout get         │ get(timeout=)      │ poll(timeout)      │
│ Task tracking       │ JoinableQueue      │ No built-in        │
│ Async version       │ asyncio.Queue      │ No direct equiv    │
│ Multi-process       │ multiprocessing.Q  │ No (use sockets)   │
└─────────────────────┴────────────────────┴────────────────────┘
"""


async def main():
    print("=" * 60)
    print("BASIC QUEUE")
    print("=" * 60)
    basic_queue_example()
    
    print("\n" + "=" * 60)
    print("PRODUCER-CONSUMER")
    print("=" * 60)
    producer_consumer_example()
    
    print("\n" + "=" * 60)
    print("LIFO QUEUE")
    print("=" * 60)
    lifo_queue_example()
    
    print("\n" + "=" * 60)
    print("PRIORITY QUEUE")
    print("=" * 60)
    priority_queue_example()
    
    print("\n" + "=" * 60)
    print("QUEUE TIMEOUTS")
    print("=" * 60)
    queue_timeout_example()
    
    print("\n" + "=" * 60)
    print("JOINABLE QUEUE")
    print("=" * 60)
    joinable_queue_example()
    
    print("\n" + "=" * 60)
    print("ASYNCIO QUEUE")
    print("=" * 60)
    await asyncio_queue_example()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Cancellation {#cancellation}

```python
"""
CANCELLATION
============
Stopping running tasks cleanly.
"""

import asyncio
import threading
import time
import concurrent.futures


# =============================================================================
# 1. BASIC ASYNCIO CANCELLATION
# =============================================================================

async def basic_cancellation_example():
    """Cancelling an asyncio task"""
    
    async def long_running_task():
        try:
            for i in range(10):
                print(f"  Working... {i}")
                await asyncio.sleep(0.5)
            return "Completed"
        except asyncio.CancelledError:
            print("  Task was cancelled! Cleaning up...")
            await asyncio.sleep(0.5)  # Cleanup
            raise  # Must re-raise!
    
    # Create and start task
    task = asyncio.create_task(long_running_task())
    
    # Let it run a bit
    await asyncio.sleep(1.2)
    
    # Cancel the task
    print("Cancelling task...")
    task.cancel()
    
    # Wait for cancellation to complete
    try:
        await task
    except asyncio.CancelledError:
        print("Task cancellation confirmed")


# =============================================================================
# 2. CANCEL MULTIPLE TASKS
# =============================================================================

async def cancel_multiple_tasks_example():
    """Cancelling a group of tasks"""
    
    async def worker(worker_id):
        try:
            for i in range(10):
                print(f"  Worker {worker_id}: {i}")
                await asyncio.sleep(0.5)
        except asyncio.CancelledError:
            print(f"  Worker {worker_id}: Cancelled")
            raise
    
    # Create multiple tasks
    tasks = [asyncio.create_task(worker(i)) for i in range(5)]
    
    # Let them run
    await asyncio.sleep(1.5)
    
    # Cancel all
    print("Cancelling all tasks...")
    for task in tasks:
        task.cancel()
    
    # Wait for all cancellations
    results = await asyncio.gather(*tasks, return_exceptions=True)
    print(f"Results: {results}")  # All CancelledError


# =============================================================================
# 3. CANCELLATION WITH TIMEOUT
# =============================================================================

async def cancellation_with_timeout():
    """Timeout automatically cancels"""
    
    async def slow_task():
        try:
            await asyncio.sleep(10)
            return "Done"
        except asyncio.CancelledError:
            print("  Cancelled due to timeout")
            raise
    
    try:
        await asyncio.wait_for(slow_task(), timeout=1.0)
    except asyncio.TimeoutError:
        print("Timeout!")


# =============================================================================
# 4. CANCELLATION-SAFE CODE
# =============================================================================

async def cancellation_safe_example():
    """Writing code that handles cancellation properly"""
    
    # BAD: Resource leak on cancellation
    async def bad_task():
        f = await asyncio.sleep(0)  # Simulate opening resource
        await asyncio.sleep(10)  # Cancelled here - resource leaked!
        # f.close() never called
    
    # GOOD: Use async with for cleanup
    async def good_task():
        async def get_resource():
            await asyncio.sleep(0)
            class Resource:
                async def close(self):
                    print("  Resource closed")
            return Resource()
        
        async with get_resource() as resource:  # __aexit__ called on cancel
            await asyncio.sleep(10)
    
    # GOOD: Use finally block
    async def good_task_with_finally():
        resource = None
        try:
            await asyncio.sleep(0)
            resource = "some resource"
            await asyncio.sleep(10)
        except asyncio.CancelledError:
            print("  Cancelled, cleaning up in finally")
            raise
        finally:
            if resource:
                print("  Finally: Resource cleaned up")
    
    # Test good_task_with_finally
    task = asyncio.create_task(good_task_with_finally())
    await asyncio.sleep(0.5)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("Cancellation handled cleanly")


# =============================================================================
# 5. SHIELDING FROM CANCELLATION
# =============================================================================

async def shield_example():
    """shield() prevents cancellation of inner task"""
    
    async def critical_operation():
        print("  Critical: Starting...")
        await asyncio.sleep(2)
        print("  Critical: Completed!")
        return "Critical result"
    
    async def outer_task():
        try:
            # Shield protects critical_operation from cancellation
            result = await asyncio.shield(critical_operation())
            return result
        except asyncio.CancelledError:
            print("  Outer cancelled, but critical still running!")
            raise
    
    task = asyncio.create_task(outer_task())
    
    # Cancel immediately
    await asyncio.sleep(0.1)
    task.cancel()
    
    try:
        await task
    except asyncio.CancelledError:
        print("Outer task cancelled")
    
    # Wait a bit to see critical operation complete
    await asyncio.sleep(2.5)


# =============================================================================
# 6. THREAD CANCELLATION (LIMITED)
# =============================================================================

def thread_cancellation_example():
    """Threads can't be forcefully stopped - use cooperative cancellation"""
    
    # Python threads cannot be killed!
    # Only daemon threads are killed when main exits
    
    stop_flag = threading.Event()
    
    def worker(worker_id):
        print(f"Worker {worker_id}: Starting")
        while not stop_flag.is_set():  # Check flag periodically
            print(f"Worker {worker_id}: Working...")
            time.sleep(0.5)
        print(f"Worker {worker_id}: Stopped cleanly")
    
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(3)]
    for t in threads:
        t.start()
    
    # Let them work
    time.sleep(1.5)
    
    # Signal stop
    print("Signalling stop...")
    stop_flag.set()
    
    for t in threads:
        t.join()
    
    print("All threads stopped")


# =============================================================================
# 7. FUTURE CANCELLATION
# =============================================================================

def future_cancellation_example():
    """Cancelling concurrent.futures.Future"""
    
    def long_work(n):
        for i in range(n):
            time.sleep(0.5)
        return f"Done after {n} iterations"
    
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future = executor.submit(long_work, 10)
        
        # Try to cancel
        time.sleep(0.5)
        cancelled = future.cancel()
        print(f"Cancel successful: {cancelled}")  # Likely False if already running
        
        if not cancelled:
            print("Task was already running, can't cancel")
            result = future.result(timeout=5)
            print(f"Result: {result}")


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON CANCELLATION
============================

Python asyncio:
```python
task = asyncio.create_task(long_operation())
task.cancel()  # Request cancellation
try:
    await task
except asyncio.CancelledError:
    print("Cancelled")
```

Java (Future):
```java
Future<?> future = executor.submit(() -> longOperation());
future.cancel(true);  // true = interrupt if running
```

Java (Virtual Threads):
```java
Thread vt = Thread.startVirtualThread(() -> {
    try {
        longOperation();
    } catch (InterruptedException e) {
        // Handle interruption
    }
});
vt.interrupt();  // Set interrupt flag
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ Cancel mechanism    │ Cooperative        │ Interrupt flag     │
│ Exception           │ CancelledError     │ InterruptedException│
│ Must re-raise       │ YES                │ Usually catch      │
│ Shield              │ asyncio.shield()   │ No direct equiv    │
│ Thread cancel       │ Impossible!        │ interrupt()        │
│ Future cancel       │ cancel()           │ cancel(mayInterrupt)│
│ Cleanup guarantee   │ async with/finally │ finally block      │
│ Cancel check        │ Automatic at await │ Thread.interrupted()│
└─────────────────────┴────────────────────┴────────────────────┘

CRITICAL DIFFERENCES:
1. Python asyncio: Cancellation is cooperative, checked at every await
2. Java threads: Interruption is cooperative, checked at blocking ops
3. Python threads: CANNOT be cancelled at all!
4. Java futures: cancel(true) attempts to interrupt
"""


async def main():
    print("=" * 60)
    print("BASIC CANCELLATION")
    print("=" * 60)
    await basic_cancellation_example()
    
    print("\n" + "=" * 60)
    print("CANCEL MULTIPLE TASKS")
    print("=" * 60)
    await cancel_multiple_tasks_example()
    
    print("\n" + "=" * 60)
    print("CANCELLATION WITH TIMEOUT")
    print("=" * 60)
    await cancellation_with_timeout()
    
    print("\n" + "=" * 60)
    print("CANCELLATION-SAFE CODE")
    print("=" * 60)
    await cancellation_safe_example()
    
    print("\n" + "=" * 60)
    print("SHIELD EXAMPLE")
    print("=" * 60)
    await shield_example()
    
    print("\n" + "=" * 60)
    print("THREAD CANCELLATION")
    print("=" * 60)
    thread_cancellation_example()
    
    print("\n" + "=" * 60)
    print("FUTURE CANCELLATION")
    print("=" * 60)
    future_cancellation_example()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Backpressure {#backpressure}

```python
"""
BACKPRESSURE
============
Controlling the flow of data when producer is faster than consumer.
Prevents memory overflow when processing can't keep up with input.
"""

import asyncio
import time
import random
from collections import deque
from dataclasses import dataclass
from typing import AsyncIterator


# =============================================================================
# 1. BACKPRESSURE WITH BOUNDED QUEUE
# =============================================================================

async def bounded_queue_backpressure():
    """Simple backpressure using bounded queue"""
    
    queue = asyncio.Queue(maxsize=5)  # Small buffer
    produced = 0
    consumed = 0
    
    async def producer():
        nonlocal produced
        for i in range(20):
            # put() will BLOCK when queue is full - this is backpressure!
            await queue.put(i)
            produced += 1
            print(f"Produced: {i} (queue size: {queue.qsize()})")
            await asyncio.sleep(0.1)  # Fast producer
    
    async def consumer():
        nonlocal consumed
        while True:
            item = await queue.get()
            consumed += 1
            print(f"  Consumed: {item}")
            await asyncio.sleep(0.3)  # Slow consumer - creates backpressure
            queue.task_done()
    
    consumer_task = asyncio.create_task(consumer())
    await producer()
    await queue.join()
    consumer_task.cancel()
    
    print(f"\nProduced: {produced}, Consumed: {consumed}")
    print("Backpressure slowed down producer when queue was full!")


# =============================================================================
# 2. BACKPRESSURE WITH SEMAPHORE
# =============================================================================

async def semaphore_backpressure():
    """Using semaphore to limit in-flight requests"""
    
    MAX_IN_FLIGHT = 3
    semaphore = asyncio.Semaphore(MAX_IN_FLIGHT)
    
    async def process_request(request_id):
        async with semaphore:
            print(f"Request {request_id}: Started (in-flight: {MAX_IN_FLIGHT - semaphore._value})")
            await asyncio.sleep(random.uniform(0.5, 1.5))
            print(f"Request {request_id}: Completed")
            return f"Result {request_id}"
    
    # Submit many requests - only 3 run at a time
    requests = range(10)
    results = await asyncio.gather(*[process_request(i) for i in requests])
    print(f"\nProcessed {len(results)} requests with max {MAX_IN_FLIGHT} concurrent")


# =============================================================================
# 3. ASYNC GENERATOR WITH BACKPRESSURE
# =============================================================================

async def async_generator_backpressure():
    """Async generators naturally provide backpressure"""
    
    async def fast_producer() -> AsyncIterator[int]:
        """Produces values quickly"""
        for i in range(10):
            print(f"  Producing {i}")
            yield i
            # Producer only continues when consumer requests next value
            await asyncio.sleep(0.1)
    
    async def slow_consumer(stream: AsyncIterator[int]):
        """Consumes values slowly - backpressure propagates to producer"""
        async for value in stream:
            print(f"Consuming {value}")
            await asyncio.sleep(0.3)  # Slow consumer
    
    print("Async generator backpressure:")
    await slow_consumer(fast_producer())
    print("Consumer speed controlled producer!")


# =============================================================================
# 4. RATE-LIMITED PROCESSOR
# =============================================================================

async def rate_limited_processor():
    """Process items with rate limiting"""
    
    class RateLimiter:
        def __init__(self, rate: float):
            """rate = items per second"""
            self.rate = rate
            self.interval = 1.0 / rate
            self.last_time = 0
            self.lock = asyncio.Lock()
        
        async def acquire(self):
            async with self.lock:
                now = time.time()
                wait_time = self.interval - (now - self.last_time)
                if wait_time > 0:
                    await asyncio.sleep(wait_time)
                self.last_time = time.time()
    
    limiter = RateLimiter(rate=2)  # 2 items per second
    
    async def process(item):
        await limiter.acquire()
        print(f"Processed {item} at {time.strftime('%H:%M:%S.%f')[:-3]}")
    
    start = time.time()
    await asyncio.gather(*[process(i) for i in range(6)])
    elapsed = time.time() - start
    print(f"\nProcessed 6 items at 2/s in {elapsed:.2f}s (expected ~2.5s)")


# =============================================================================
# 5. WINDOWED BACKPRESSURE
# =============================================================================

async def windowed_backpressure():
    """Sliding window rate limiting"""
    
    class SlidingWindowLimiter:
        def __init__(self, max_requests: int, window_seconds: float):
            self.max_requests = max_requests
            self.window = window_seconds
            self.timestamps = deque()
            self.lock = asyncio.Lock()
        
        async def acquire(self):
            async with self.lock:
                now = time.time()
                
                # Remove old timestamps outside window
                while self.timestamps and self.timestamps[0] < now - self.window:
                    self.timestamps.popleft()
                
                # Wait if at capacity
                if len(self.timestamps) >= self.max_requests:
                    sleep_time = self.timestamps[0] + self.window - now
                    if sleep_time > 0:
                        await asyncio.sleep(sleep_time)
                        # Clean up again after sleeping
                        while self.timestamps and self.timestamps[0] < time.time() - self.window:
                            self.timestamps.popleft()
                
                self.timestamps.append(time.time())
    
    # 3 requests per 2 seconds
    limiter = SlidingWindowLimiter(max_requests=3, window_seconds=2.0)
    
    async def request(n):
        await limiter.acquire()
        print(f"Request {n} at {time.strftime('%H:%M:%S.%f')[:-3]}")
    
    await asyncio.gather(*[request(i) for i in range(8)])


# =============================================================================
# 6. REACTIVE-STYLE BACKPRESSURE
# =============================================================================

async def reactive_style_backpressure():
    """Simulating reactive streams with backpressure"""
    
    @dataclass
    class Subscription:
        demand: int = 0
        queue: asyncio.Queue = None
        cancelled: bool = False
        
        def __post_init__(self):
            self.queue = asyncio.Queue()
        
        def request(self, n: int):
            """Consumer requests n more items"""
            self.demand += n
        
        def cancel(self):
            self.cancelled = True
    
    async def publisher(subscription: Subscription):
        """Publisher that respects demand"""
        item = 0
        while not subscription.cancelled:
            if subscription.demand > 0:
                await subscription.queue.put(item)
                subscription.demand -= 1
                item += 1
                await asyncio.sleep(0.1)  # Production time
            else:
                # No demand - wait
                await asyncio.sleep(0.1)
    
    async def subscriber(subscription: Subscription, name: str):
        """Subscriber that controls demand"""
        subscription.request(3)  # Initial demand
        
        received = 0
        while received < 8:
            item = await subscription.queue.get()
            received += 1
            print(f"{name}: Got {item}")
            
            # Slow processing
            await asyncio.sleep(0.2)
            
            # Request more based on capacity
            if subscription.demand < 2:
                subscription.request(2)
    
    sub = Subscription()
    pub_task = asyncio.create_task(publisher(sub))
    sub_task = asyncio.create_task(subscriber(sub, "Sub-1"))
    
    await sub_task
    sub.cancel()
    pub_task.cancel()
    
    try:
        await asyncio.gather(pub_task, sub_task)
    except asyncio.CancelledError:
        pass
    
    print("Reactive backpressure complete!")


# =============================================================================
# 7. MEMORY-BASED BACKPRESSURE
# =============================================================================

async def memory_based_backpressure():
    """Pause production when memory is high"""
    
    class MemoryAwareQueue:
        def __init__(self, max_memory_mb: float = 1):
            self.queue = asyncio.Queue()
            self.max_memory = max_memory_mb * 1024 * 1024
            self.current_memory = 0
            self.lock = asyncio.Lock()
        
        async def put(self, item, item_size: int):
            """Put with memory-based backpressure"""
            while True:
                async with self.lock:
                    if self.current_memory + item_size <= self.max_memory:
                        self.queue.put_nowait(item)
                        self.current_memory += item_size
                        return
                # Memory full - wait and retry
                await asyncio.sleep(0.1)
        
        async def get(self):
            """Get and update memory tracking"""
            item, size = await self.queue.get()
            async with self.lock:
                self.current_memory -= size
            return item
        
        def qsize(self):
            return self.queue.qsize()
        
        def memory_usage(self):
            return self.current_memory / (1024 * 1024)
    
    queue = MemoryAwareQueue(max_memory_mb=0.001)  # Very small for demo
    
    async def producer():
        for i in range(20):
            item_size = 100  # bytes
            await queue.put((i, item_size), item_size)
            print(f"Produced {i}, memory: {queue.memory_usage():.4f} MB")
            await asyncio.sleep(0.05)
    
    async def consumer():
        for _ in range(20):
            item, _ = await queue.get()
            print(f"  Consumed {item}, memory: {queue.memory_usage():.4f} MB")
            await asyncio.sleep(0.2)
    
    await asyncio.gather(producer(), consumer())


# =============================================================================
# JAVA COMPARISON
# =============================================================================

"""
JAVA VS PYTHON BACKPRESSURE
============================

Python (manual):
```python
queue = asyncio.Queue(maxsize=10)
await queue.put(item)  # Blocks when full
item = await queue.get()  # Blocks when empty
```

Java (Reactor - Project Reactor):
```java
Flux.range(0, 100)
    .onBackpressureBuffer(10)  // Buffer up to 10
    .onBackpressureDrop()      // Or drop items
    .subscribe(item -> {
        // Process
    });
```

Java (RxJava):
```java
Observable.range(0, 100)
    .onBackpressureBuffer(10)
    .onBackpressureDrop()
    .subscribe(item -> {
        // Process
    });
```

Java (Flow API - Java 9+):
```java
// Publisher
SubmissionPublisher<Integer> publisher = new SubmissionPublisher<>(executor, 10);

// Subscriber
publisher.subscribe(new Flow.Subscriber<>() {
    private Flow.Subscription subscription;
    
    public void onSubscribe(Flow.Subscription s) {
        this.subscription = s;
        s.request(1);  // Initial demand
    }
    
    public void onNext(Integer item) {
        // Process
        subscription.request(1);  // Request more
    }
    // ...
});
```

Key Differences:
┌─────────────────────┬────────────────────┬────────────────────┐
│ Feature             │ Python             │ Java               │
├─────────────────────┼────────────────────┼────────────────────┤
│ Built-in support    │ NO (manual)        │ YES (Reactor/RxJava)│
│ Bounded queue       │ Queue(maxsize=n)   │ onBackpressureBuffer│
│ Drop strategy       │ Manual             │ onBackpressureDrop │
│ Latest strategy     │ Manual             │ onBackpressureLatest│
│ Error strategy      │ Manual             │ onErrorResume      │
│ Demand signaling    │ Manual             │ request(n)         │
│ Flow control        │ Blocking put       │ Reactive pull      │
│ Memory-based        │ Manual             │ onBackpressureBuffer(size)│
└─────────────────────┴────────────────────┴────────────────────┘

Python lacks built-in reactive streams, but can implement similar patterns
manually using asyncio.Queue and custom logic.
"""


async def main():
    print("=" * 60)
    print("BOUNDED QUEUE BACKPRESSURE")
    print("=" * 60)
    await bounded_queue_backpressure()
    
    print("\n" + "=" * 60)
    print("SEMAPHORE BACKPRESSURE")
    print("=" * 60)
    await semaphore_backpressure()
    
    print("\n" + "=" * 60)
    print("ASYNC GENERATOR BACKPRESSURE")
    print("=" * 60)
    await async_generator_backpressure()
    
    print("\n" + "=" * 60)
    print("RATE-LIMITED PROCESSOR")
    print("=" * 60)
    await rate_limited_processor()
    
    print("\n" + "=" * 60)
    print("WINDOWED BACKPRESSURE")
    print("=" * 60)
    await windowed_backpressure()
    
    print("\n" + "=" * 60)
    print("REACTIVE-STYLE BACKPRESSURE")
    print("=" * 60)
    await reactive_style_backpressure()
    
    print("\n" + "=" * 60)
    print("MEMORY-BASED BACKPRESSURE")
    print("=" * 60)
    await memory_based_backpressure()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Java Comparison Summary {#java-comparison}

```python
"""
=============================================================================
COMPLETE JAVA VS PYTHON CONCURRENCY COMPARISON
=============================================================================

DECISION MATRIX
===============

┌─────────────────────┬───────────────────────────┬───────────────────────────┐
│ Scenario            │ Python                    │ Java                      │
├─────────────────────┼───────────────────────────┼───────────────────────────┤
│ CPU-bound parallel  │ multiprocessing           │ Threads/Parallel Streams  │
│ IO-bound few (<100) │ threading                 │ Threads                   │
│ IO-bound many       │ asyncio                   │ Virtual Threads (21+)     │
│ External process    │ subprocess                │ ProcessBuilder            │
│ Shared state        │ Manager/Value/Array       │ Just use variables        │
│ Structured concur.  │ TaskGroup (3.11+)         │ StructuredTaskScope (21+) │
│ Reactive streams    │ Manual + third-party      │ Reactor/RxJava built-in   │
=============================================================================

SYNTAX COMPARISON
=================

THREAD CREATION
---------------
Python:
    t = threading.Thread(target=func, args=(x,))
    t.start()
    t.join()

Java:
    Thread t = new Thread(() -> func(x));
    t.start();
    t.join();

THREAD POOL
-----------
Python:
    with ThreadPoolExecutor(4) as executor:
        future = executor.submit(func, x)
        result = future.result()

Java:
    ExecutorService executor = Executors.newFixedThreadPool(4);
    Future<Integer> future = executor.submit(() -> func(x));
    int result = future.get();
    executor.shutdown();

ASYNC/AWAIT
-----------
Python:
    async def fetch():
        data = await http_get(url)
        return data
    
    result = asyncio.run(fetch())

Java (Virtual Threads 21+):
    String result = Thread.startVirtualThread(() -> {
        return httpClient.send(request, BodyHandlers.ofString()).body();
    }).join();

FUTURE CHAINING
---------------
Python:
    # Manual
    result1 = await step1()
    result2 = await step2(result1)

Java (CompletableFuture):
    CompletableFuture<String> result = step1()
        .thenCompose(r1 -> step2(r1))
        .thenApply(r2 -> transform(r2))
        .exceptionally(ex -> handleError(ex));

LOCKING
-------
Python:
    with lock:
        # Critical section

Java:
    synchronized(lock) {
        // Critical section
    }
    // OR
    lock.lock();
    try {
        // Critical section
    } finally {
        lock.unlock();
    }

QUEUE
-----
Python:
    q = Queue(maxsize=10)
    q.put(item)  # Blocks if full
    item = q.get()  # Blocks if empty

Java:
    BlockingQueue<T> q = new LinkedBlockingQueue<>(10);
    q.put(item);  // Blocks if full
    T item = q.take();  // Blocks if empty

CANCELLATION
------------
Python (asyncio):
    task.cancel()
    try:
        await task
    except CancelledError:
        pass

Java (threads):
    thread.interrupt();
    // In thread:
    if (Thread.interrupted()) {
        // Handle
    }

STRUCTURED CONCURRENCY
----------------------
Python (3.11+):
    async with asyncio.TaskGroup() as tg:
        t1 = tg.create_task(fetch_user())
        t2 = tg.create_task(fetch_posts())
    # Both guaranteed complete

Java (21+):
    try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
        Subtask<User> user = scope.fork(() -> fetchUser());
        Subtask<List<Post>> posts = scope.fork(() -> fetchPosts());
        scope.join();
        scope.throwIfFailed();
    }

=============================================================================
WHY PYTHON IS DIFFERENT: THE GIL
=============================================================================

CPython has a Global Interpreter Lock (GIL):
- Only ONE thread can execute Python bytecode at a time
- IO operations release the GIL → threading works for IO
- CPU operations hold the GIL → threading is useless for CPU
- Solution for CPU: Use processes (each has its own GIL)

Java has NO GIL:
- Multiple threads truly execute in parallel
- Threads work for BOTH CPU and IO tasks
- No need for separate process mechanism

=============================================================================
PYTHON CONCURRENCY MODULES SUMMARY
=============================================================================

┌─────────────────────┬─────────────────────────────────────────────────────┐
│ Module              │ Use Case                                           │
├─────────────────────┼─────────────────────────────────────────────────────┤
│ threading           │ IO-bound, moderate concurrency (<100 threads)      │
│ multiprocessing     │ CPU-bound, true parallelism                        │
│ concurrent.futures  │ High-level thread/process pool interface            │
│ subprocess          │ Running external commands                          │
│ asyncio             │ IO-bound, high concurrency (1000+ operations)       │
│ queue               │ Thread-safe FIFO/LIFO/Priority queues               │
│ multiprocessing.Q   │ Process-safe queues                                │
│ asyncio.Queue       │ Async-safe queues                                  │
=============================================================================

=============================================================================
QUICK REFERENCE: WHEN TO USE WHAT
=============================================================================

                        │ CPU-Bound    │ IO-Bound
                        │              │
Low concurrency (<10)   │ multiprocessing │ threading
                        │              │
Medium (10-100)         │ multiprocessing │ threading or asyncio
                        │              │
High (100+)             │ multiprocessing │ asyncio ONLY
                        │              │
External programs       │ subprocess    │ subprocess

=============================================================================
"""

def print_summary():
    print(__doc__)

if __name__ == "__main__":
    print_summary()
```

---

## Final Cheat Sheet

```python
"""
PYTHON CONCURRENCY CHEAT SHEET
==============================
"""

# =============================================================================
# QUICK START PATTERNS
# =============================================================================

# Pattern 1: Simple background task (threading)
import threading
import time

def background_work():
    time.sleep(2)
    return "Done"

thread = threading.Thread(target=background_work)
thread.start()
thread.join()  # Wait


# Pattern 2: Thread pool
from concurrent.futures import ThreadPoolExecutor

def process(x):
    return x * x

with ThreadPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(process, range(10)))


# Pattern 3: Process pool (CPU-bound)
from concurrent.futures import ProcessPoolExecutor

def cpu_work(n):
    return sum(i*i for i in range(n))

with ProcessPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(cpu_work, [1000000] * 4))


# Pattern 4: Async IO
import asyncio

async def fetch(url):
    await asyncio.sleep(1)  # Simulate IO
    return f"Data from {url}"

async def main():
    tasks = [fetch(f"url{i}") for i in range(10)]
    results = await asyncio.gather(*tasks)
    return results

results = asyncio.run(main())


# Pattern 5: TaskGroup (Python 3.11+)
async def main_with_group():
    async with asyncio.TaskGroup() as tg:
        t1 = tg.create_task(fetch("url1"))
        t2 = tg.create_task(fetch("url2"))
    return t1.result(), t2.result()


# Pattern 6: Producer-Consumer
from queue import Queue

q = Queue(maxsize=10)

def producer():
    for i in range(100):
        q.put(i)

def consumer():
    while True:
        item = q.get()
        # Process item
        q.task_done()

threading.Thread(target=producer).start()
threading.Thread(target=consumer, daemon=True).start()
q.join()


# Pattern 7: Lock
from threading import Lock

lock = Lock()
counter = 0

def increment():
    global counter
    with lock:
        counter += 1


# Pattern 8: Semaphore (rate limiting)
import asyncio

sem = asyncio.Semaphore(5)  # Max 5 concurrent

async def limited_task():
    async with sem:
        await asyncio.sleep(1)


# Pattern 9: Run blocking code in async
async def async_main():
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, blocking_function)


# Pattern 10: Subprocess
import subprocess

result = subprocess.run(
    ["ls", "-la"],
    capture_output=True,
    text=True,
    check=True
)
print(result.stdout)


# =============================================================================
# COMMON MISTAKES TO AVOID
# =============================================================================

"""
❌ MISTAKE 1: Using threads for CPU-bound work
   → Use multiprocessing instead

❌ MISTAKE 2: Not handling exceptions in threads
   → Threads silently swallow exceptions!
   → Use ThreadWithException pattern or concurrent.futures

❌ MISTAKE 3: Forgetting to join() threads
   → Program may exit before threads complete
   → Or use daemon threads if early exit is OK

❌ MISTAKE 4: Mixing async and sync incorrectly
   → Don't use time.sleep() in async code
   → Use asyncio.sleep() instead
   → Use run_in_executor() for blocking calls

❌ MISTAKE 5: Not re-raising CancelledError
   → Always re-raise in async code!
   → Or use async with for automatic cleanup

❌ MISTAKE 6: Deadlocks with multiple locks
   → Always acquire locks in same order
   → Or use timeout

❌ MISTAKE 7: Race conditions without synchronization
   → counter += 1 is NOT atomic!
   → Always use locks for shared mutable state

❌ MISTAKE 8: Not using if __name__ == "__main__" with multiprocessing
   → Required on Windows (spawn method)
   → Good practice everywhere

❌ MISTAKE 9: Creating too many threads
   → Threads have overhead (~8MB stack each)
   → Use thread pool or asyncio for many tasks

❌ MISTAKE 10: Forgetting queue.task_done()
   → Required for queue.join() to work
   → Use in consumer after processing
"""

print("Cheat sheet loaded!")
```

---

This comprehensive guide covers all the topics you requested. Here's a summary of what you've learned:

## Key Takeaways

| Concept | Python | Java |
|---------|--------|------|
| **GIL** | Limits threads to 1 CPU core for Python code | No GIL - true parallelism |
| **CPU-bound** | Use `multiprocessing` | Use threads/parallel streams |
| **IO-bound (few)** | Use `threading` | Use threads |
| **IO-bound (many)** | Use `asyncio` | Use virtual threads (21+) |
| **External process** | `subprocess` | `ProcessBuilder` |
| **Structured concurrency** | `TaskGroup` (3.11+) | `StructuredTaskScope` (21+) |
| **Futures** | Two types (asyncio vs concurrent) | `CompletableFuture` |
| **Backpressure** | Manual with bounded queues | Built-in reactive streams |

The most important thing to remember: **In Python, threading is for IO-bound, multiprocessing is for CPU-bound.** This is fundamentally different from Java where threads work for both.