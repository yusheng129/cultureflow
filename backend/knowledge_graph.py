"""
街头文化知识图谱
用于构建和查询城市、艺术家、事件之间的关系
"""

import json
from collections import defaultdict

class CultureKnowledgeGraph:
    """街头文化知识图谱"""

    def __init__(self):
        self.nodes = {
            'cities': {},      # 城市节点
            'artists': {},     # 艺术家节点
            'events': {},      # 事件节点
            'genres': {}       # 风格节点
        }
        self.edges = []        # 关系边

    def add_city(self, city_id, city_data):
        """添加城市节点"""
        self.nodes['cities'][city_id] = {
            'id': city_id,
            'name': city_data.get('name', {}),
            'country': city_data.get('country', ''),
            'coords': city_data.get('coords', []),
            'types': city_data.get('types', []),
            'score': city_data.get('score', 0),
            'artists': city_data.get('artists', []),
            'landmarks': city_data.get('landmarks', []),
            'events': city_data.get('events', [])
        }

        # 添加城市-文化类型关系
        for culture_type in city_data.get('types', []):
            self.add_edge(city_id, culture_type, 'has_culture')

            # 添加文化类型节点
            if culture_type not in self.nodes['genres']:
                self.nodes['genres'][culture_type] = {
                    'id': culture_type,
                    'name': culture_type,
                    'cities': []
                }
            self.nodes['genres'][culture_type]['cities'].append(city_id)

        # 添加城市-艺术家关系
        for artist in city_data.get('artists', []):
            artist_name = artist if isinstance(artist, str) else artist.get('n', '')
            if artist_name:
                artist_id = f"artist_{artist_name.lower().replace(' ', '_').replace('-', '_')}"

                if artist_id not in self.nodes['artists']:
                    self.nodes['artists'][artist_id] = {
                        'id': artist_id,
                        'name': artist_name,
                        'cities': []
                    }

                self.nodes['artists'][artist_id]['cities'].append(city_id)
                self.add_edge(artist_id, city_id, 'based_in')

        # 添加城市-事件关系
        for event in city_data.get('events', []):
            event_name = event if isinstance(event, str) else event.get('d', '')
            if event_name:
                event_id = f"event_{event_name.lower().replace(' ', '_')}"
                self.nodes['events'][event_id] = {
                    'id': event_id,
                    'name': event_name,
                    'city': city_id
                }
                self.add_edge(event_id, city_id, 'held_in')

    def add_edge(self, from_node, to_node, relation_type):
        """添加关系边"""
        self.edges.append({
            'from': from_node,
            'to': to_node,
            'type': relation_type
        })

    def build_from_cities_data(self, cities_data):
        """从城市数据构建知识图谱"""
        for city in cities_data:
            city_id = city.get('id', '')
            if city_id:
                self.add_city(city_id, city)

        return self

    def get_related_cities(self, city_id):
        """获取相关城市（基于共同文化类型）"""
        if city_id not in self.nodes['cities']:
            return []

        city = self.nodes['cities'][city_id]
        city_types = set(city.get('types', []))

        related = []
        for cid, c in self.nodes['cities'].items():
            if cid != city_id:
                common_types = city_types & set(c.get('types', []))
                if common_types:
                    similarity = len(common_types) / len(city_types | set(c.get('types', [])))
                    related.append({
                        'id': cid,
                        'name': c.get('name', {}),
                        'common_types': list(common_types),
                        'similarity': round(similarity, 2)
                    })

        # 按相似度排序
        related.sort(key=lambda x: x['similarity'], reverse=True)
        return related[:5]

    def get_city_network(self, city_id):
        """获取城市的关系网络"""
        if city_id not in self.nodes['cities']:
            return None

        city = self.nodes['cities'][city_id]

        # 获取该城市的艺术家
        city_artists = []
        for artist_id, artist in self.nodes['artists'].items():
            if city_id in artist.get('cities', []):
                city_artists.append(artist)

        # 获取该城市的事件
        city_events = []
        for event_id, event in self.nodes['events'].items():
            if event.get('city') == city_id:
                city_events.append(event)

        # 获取该城市的文化类型
        city_genres = []
        for g in city.get('types', []):
            if g in self.nodes['genres']:
                city_genres.append({
                    'id': g,
                    'name': g,
                    'city_count': len(self.nodes['genres'][g].get('cities', []))
                })

        return {
            'city': {
                'id': city['id'],
                'name': city.get('name', {}),
                'country': city.get('country', ''),
                'coords': city.get('coords', []),
                'types': city.get('types', []),
                'score': city.get('score', 0)
            },
            'artists': city_artists,
            'events': city_events,
            'genres': city_genres,
            'related_cities': self.get_related_cities(city_id)
        }

    def get_artist_network(self, artist_id):
        """获取艺术家的关系网络"""
        if artist_id not in self.nodes['artists']:
            return None

        artist = self.nodes['artists'][artist_id]

        # 获取艺术家所在的城市
        cities = []
        for cid in artist.get('cities', []):
            if cid in self.nodes['cities']:
                cities.append({
                    'id': cid,
                    'name': self.nodes['cities'][cid].get('name', {}),
                    'country': self.nodes['cities'][cid].get('country', ''),
                    'types': self.nodes['cities'][cid].get('types', [])
                })

        return {
            'artist': artist,
            'cities': cities
        }

    def search_by_culture_type(self, culture_type):
        """按文化类型搜索城市"""
        if culture_type not in self.nodes['genres']:
            return {
                'culture_type': culture_type,
                'cities': [],
                'total': 0
            }

        genre = self.nodes['genres'][culture_type]
        cities = []
        for cid in genre.get('cities', []):
            if cid in self.nodes['cities']:
                c = self.nodes['cities'][cid]
                cities.append({
                    'id': cid,
                    'name': c.get('name', {}),
                    'country': c.get('country', ''),
                    'score': c.get('score', 0)
                })

        # 按评分排序
        cities.sort(key=lambda x: x.get('score', 0), reverse=True)

        return {
            'culture_type': culture_type,
            'cities': cities,
            'total': len(cities)
        }

    def get_statistics(self):
        """获取知识图谱统计信息"""
        return {
            'total_cities': len(self.nodes['cities']),
            'total_artists': len(self.nodes['artists']),
            'total_events': len(self.nodes['events']),
            'total_genres': len(self.nodes['genres']),
            'total_edges': len(self.edges)
        }

    def export_graph(self):
        """导出图谱数据（用于可视化）"""
        nodes_list = []

        # 城市节点
        for city_id, city in self.nodes['cities'].items():
            name = city.get('name', {})
            if isinstance(name, dict):
                label = name.get('zh', city_id)
            else:
                label = str(name)
            nodes_list.append({
                'id': city_id,
                'label': label,
                'type': 'city',
                'group': 'city'
            })

        # 艺术家节点
        for artist_id, artist in self.nodes['artists'].items():
            nodes_list.append({
                'id': artist_id,
                'label': artist['name'],
                'type': 'artist',
                'group': 'artist'
            })

        # 文化类型节点
        for genre_id, genre in self.nodes['genres'].items():
            nodes_list.append({
                'id': genre_id,
                'label': genre_id,
                'type': 'genre',
                'group': 'genre'
            })

        return {
            'nodes': nodes_list,
            'edges': self.edges
        }

    def find_path(self, from_node, to_node, max_depth=3):
        """查找两个节点之间的路径（BFS）"""
        if from_node not in self.nodes['cities'] and from_node not in self.nodes['artists']:
            return None
        if to_node not in self.nodes['cities'] and to_node not in self.nodes['artists']:
            return None

        # 简单的BFS实现
        visited = set()
        queue = [(from_node, [from_node])]

        while queue:
            current, path = queue.pop(0)

            if current == to_node:
                return path

            if len(path) >= max_depth:
                continue

            visited.add(current)

            # 查找相邻节点
            for edge in self.edges:
                if edge['from'] == current and edge['to'] not in visited:
                    queue.append((edge['to'], path + [edge['to']]))
                    visited.add(edge['to'])

        return None


# 全局知识图谱实例
knowledge_graph = None


def init_knowledge_graph(cities_data=None):
    """初始化知识图谱"""
    global knowledge_graph
    knowledge_graph = CultureKnowledgeGraph()

    if cities_data:
        knowledge_graph.build_from_cities_data(cities_data)

    return knowledge_graph


def get_knowledge_graph():
    """获取知识图谱实例"""
    return knowledge_graph


# 测试
if __name__ == '__main__':
    # 创建测试数据
    test_cities = [
        {
            'id': 'new_york',
            'name': {'zh': '纽约', 'en': 'New York'},
            'country': 'USA',
            'coords': [-74.0060, 40.7128],
            'types': ['hiphop', 'graffiti'],
            'score': 98,
            'artists': ['Jay-Z', 'Nas', 'Keith Haring'],
            'events': ['VMF', '壁画节']
        },
        {
            'id': 'los_angeles',
            'name': {'zh': '洛杉矶', 'en': 'Los Angeles'},
            'country': 'USA',
            'coords': [-118.2437, 34.0522],
            'types': ['skateboard', 'hiphop'],
            'score': 95,
            'artists': ['Tyler, The Creator'],
            'events': ['X Games']
        },
        {
            'id': 'tokyo',
            'name': {'zh': '东京', 'en': 'Tokyo'},
            'country': 'Japan',
            'coords': [139.6917, 35.6895],
            'types': ['skateboard', 'hiphop', 'fashion'],
            'score': 93,
            'artists': ['Kris Flip'],
            'events': ['东京时装周']
        }
    ]

    # 初始化知识图谱
    kg = init_knowledge_graph(test_cities)

    # 测试统计
    print("=" * 50)
    print("知识图谱统计:")
    stats = kg.get_statistics()
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # 测试城市网络
    print("\n" + "=" * 50)
    print("纽约的城市网络:")
    network = kg.get_city_network('new_york')
    if network:
        print(f"  城市: {network['city']['name']}")
        print(f"  艺术家: {[a['name'] for a in network['artists']]}")
        print(f"  相关城市: {[c['name'] for c in network['related_cities']]}")

    # 测试按文化类型搜索
    print("\n" + "=" * 50)
    print("hiphop 文化类型的城市:")
    result = kg.search_by_culture_type('hiphop')
    for city in result['cities']:
        print(f"  - {city['name']}")

    # 测试导出图数据
    print("\n" + "=" * 50)
    print("导出图数据:")
    graph_data = kg.export_graph()
    print(f"  节点数: {len(graph_data['nodes'])}")
    print(f"  边数: {len(graph_data['edges'])}")

    print("\n" + "=" * 50)
    print("知识图谱测试通过！")