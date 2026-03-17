---
id: "c3d4e5f6-a7b8-4c9d-0e1f-2a3b4c5d6e7f"
title: "实现线程安全的文件缓存类"
type: "code"
domain: ["programming", "python", "concurrency"]
language: "zh"
difficulty: 4
source:
  name: "代码示例库"
  url: ""
  author: "Senior Developer"
  license: "MIT"
quality_score: 0.90
created_at: "2024-01-17T09:15:00Z"
updated_at: "2024-01-17T09:15:00Z"
version: "1.0.0"
related_ids: []
tags: ["python", "threading", "cache", "file-io", "concurrency"]
---

## 代码样本 1

### 任务描述
实现一个线程安全的文件缓存类，支持：
1. 缓存文件内容避免重复读取
2. 自动过期机制
3. 线程安全的并发访问
4. 缓存大小限制

### 编程语言
python

### 代码
```python
import threading
import time
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from collections import OrderedDict
import hashlib


@dataclass
class CacheEntry:
    """缓存条目"""
    content: str
    timestamp: float
    access_count: int = 0
    file_hash: str = ""


class ThreadSafeFileCache:
    """线程安全的文件缓存类"""
    
    def __init__(self, max_size: int = 100, default_ttl: int = 300):
        """
        初始化缓存
        
        Args:
            max_size: 最大缓存条目数
            default_ttl: 默认过期时间（秒）
        """
        self._max_size = max_size
        self._default_ttl = default_ttl
        self._cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self._lock = threading.RLock()
        self._stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0
        }
    
    def _calculate_hash(self, filepath: Path) -> str:
        """计算文件哈希用于验证"""
        stat = filepath.stat()
        hash_input = f"{filepath}:{stat.st_size}:{stat.st_mtime}"
        return hashlib.md5(hash_input.encode()).hexdigest()
    
    def _is_expired(self, entry: CacheEntry) -> bool:
        """检查条目是否过期"""
        return time.time() - entry.timestamp > self._default_ttl
    
    def _evict_if_needed(self):
        """如果缓存已满，淘汰最久未使用的条目"""
        while len(self._cache) >= self._max_size:
            # 淘汰最久未使用的（OrderedDict的第一个）
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]
            self._stats['evictions'] += 1
    
    def get(self, filepath: str) -> Optional[str]:
        """
        获取文件内容（线程安全）
        
        Args:
            filepath: 文件路径
            
        Returns:
            文件内容，如果失败则返回None
        """
        path = Path(filepath)
        cache_key = str(path.resolve())
        
        with self._lock:
            entry = self._cache.get(cache_key)
            
            if entry:
                # 验证文件是否被修改
                current_hash = self._calculate_hash(path)
                
                if entry.file_hash == current_hash and not self._is_expired(entry):
                    # 缓存命中
                    entry.access_count += 1
                    self._stats['hits'] += 1
                    # 移动到末尾（最近使用）
                    self._cache.move_to_end(cache_key)
                    return entry.content
                else:
                    # 文件已修改或过期，删除缓存
                    del self._cache[cache_key]
            
            self._stats['misses'] += 1
        
        # 缓存未命中，读取文件
        try:
            content = path.read_text(encoding='utf-8')
            
            with self._lock:
                self._evict_if_needed()
                self._cache[cache_key] = CacheEntry(
                    content=content,
                    timestamp=time.time(),
                    file_hash=self._calculate_hash(path)
                )
            
            return content
            
        except Exception as e:
            print(f"读取文件失败 {filepath}: {e}")
            return None
    
    def invalidate(self, filepath: str) -> bool:
        """使特定文件的缓存失效"""
        cache_key = str(Path(filepath).resolve())
        
        with self._lock:
            if cache_key in self._cache:
                del self._cache[cache_key]
                return True
            return False
    
    def clear(self):
        """清空缓存"""
        with self._lock:
            self._cache.clear()
            self._stats = {'hits': 0, 'misses': 0, 'evictions': 0}
    
    def get_stats(self) -> Dict[str, int]:
        """获取缓存统计信息"""
        with self._lock:
            return self._stats.copy()
    
    def get_cache_info(self) -> Dict[str, Any]:
        """获取缓存详细信息"""
        with self._lock:
            return {
                'size': len(self._cache),
                'max_size': self._max_size,
                'ttl': self._default_ttl,
                'entries': [
                    {
                        'key': k[:50] + '...' if len(k) > 50 else k,
                        'access_count': v.access_count,
                        'age_seconds': int(time.time() - v.timestamp)
                    }
                    for k, v in list(self._cache.items())[-10:]  # 只显示最近10个
                ]
            }


# 单例模式，全局缓存实例
_global_cache: Optional[ThreadSafeFileCache] = None
_global_cache_lock = threading.Lock()


def get_global_cache(max_size: int = 100, default_ttl: int = 300) -> ThreadSafeFileCache:
    """获取全局缓存实例"""
    global _global_cache
    
    if _global_cache is None:
        with _global_cache_lock:
            if _global_cache is None:
                _global_cache = ThreadSafeFileCache(max_size, default_ttl)
    
    return _global_cache
```

### 解释
这个实现包含以下关键特性：

1. **线程安全**：使用`threading.RLock`确保多线程环境下的安全访问
2. **LRU淘汰策略**：使用`OrderedDict`实现最近最少使用淘汰
3. **文件变更检测**：通过文件大小和修改时间计算哈希，检测文件是否被修改
4. **过期机制**：支持TTL（生存时间），自动清理过期缓存
5. **统计信息**：记录缓存命中率、未命中率和淘汰次数
6. **单例模式**：提供全局缓存实例，方便在整个应用中使用

### 测试用例
```python
import threading
import tempfile
import time

def test_basic_functionality():
    """测试基本功能"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("Hello, World!")
        temp_path = f.name
    
    cache = ThreadSafeFileCache(max_size=10, default_ttl=60)
    
    # 测试读取
    content1 = cache.get(temp_path)
    assert content1 == "Hello, World!"
    
    # 测试缓存命中
    content2 = cache.get(temp_path)
    assert content2 == "Hello, World!"
    
    stats = cache.get_stats()
    assert stats['hits'] == 1
    assert stats['misses'] == 1
    
    print("✓ 基本功能测试通过")

def test_thread_safety():
    """测试线程安全性"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("Test content")
        temp_path = f.name
    
    cache = ThreadSafeFileCache(max_size=100)
    results = []
    
    def worker():
        for _ in range(100):
            content = cache.get(temp_path)
            results.append(content)
    
    threads = [threading.Thread(target=worker) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    
    assert all(r == "Test content" for r in results)
    print("✓ 线程安全测试通过")

def test_expiration():
    """测试过期机制"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("Expiring content")
        temp_path = f.name
    
    cache = ThreadSafeFileCache(max_size=10, default_ttl=1)  # 1秒过期
    
    content1 = cache.get(temp_path)
    assert content1 == "Expiring content"
    
    time.sleep(2)  # 等待过期
    
    # 修改文件内容
    with open(temp_path, 'w') as f:
        f.write("New content")
    
    content2 = cache.get(temp_path)
    assert content2 == "New content"
    
    print("✓ 过期机制测试通过")

if __name__ == "__main__":
    test_basic_functionality()
    test_thread_safety()
    test_expiration()
    print("\n所有测试通过！")
```

### 元数据
- 复杂度: "complex"
- 应用场景: "high-performance-file-caching"
