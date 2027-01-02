You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Hive: update_namespace_properties can't remove or blank a namespace's comment or location

> [!NOTE]
> 🤖 `claude-opus-5-5` on behalf of Prateek

### Apache Iceberg version

main (development)

### Please describe the bug 🐞

In the Hive catalog, `update_namespace_properties` cannot remove or blank out a namespace's `comment` or `location`. Depending on the case it reports a change that never happened, reports the key as missing, or fails with an internal Thrift error.

**Reproduction** (Hive 4.2.1, the version in `dev/hive/Dockerfile`; unmodified `main`):

```python
from pyiceberg.catalog.hive import HiveCatalog

catalog = HiveCatalog("hive", uri="thrift://localhost:9083", ...)
catalog.create_namespace("ns", {"comment": "original", "location": "s3a://warehouse/hive/ns.db"})

# Each call runs on its own; after each, the comment and location from load_namespace_properties("ns") are printed
catalog.update_namespace_properties("ns", removals={"comment"})
catalog.update_namespace_properties("ns", updates={"comment": ""})
catalog.update_namespace_properties("ns", updates={"location": ""})
catalog.update_namespace_properties("ns", removals={"location"})
```

Output:

```
removals={'comment'} -> PropertiesUpdateSummary(removed=[], updated=[], missing=['comment'])
   loaded: {'comment': 'original', 'location': 's3a://warehouse/hive/ns.db'}
updates={'comment': ''} -> PropertiesUpdateSummary(removed=[], updated=['comment'], missing=[])
   loaded: {'comment': 'original', 'location': 's3a://warehouse/hive/ns.db'}
updates={'location': ''} -> TApplicationException: Internal error processing alter_database
   loaded: {'comment': 'original', 'location': 's3a://warehouse/hive/ns.db'}
removals={'location'} -> PropertiesUpdateSummary(removed=[], updated=[], missing=['location'])
   loaded: {'comment': 'original', 'location': 's3a://warehouse/hive/ns.db'}
```

So:
- Removing `comment` or `location` reports the key as missing, although `load_namespace_properties` returns it.
- Setting `comment` to `""` reports it as updated, but the comment stays.
- Setting `location` to `""` fails with an internal error from the metastore. The metastore log shows `java.lang.IllegalArgumentException: Can not create a Path from an empty string` at `HMSHandler.alter_database_req(HMSHandler.java:1509)`.

**Cause in PyIceberg.** `comment` and `location` are not database parameters. They are stored in the database's `description` and `locationUri` fields ([`_annotate_namespace`](https://github.com/apache/iceberg-python/blob/c6c5024b72fab9d0f46470b6c45f48281561de4f/pyiceberg/catalog/hive.py#L262-L267)). Removals are only looked up in the parameters ([`hive.py#L931-L934`](https://github.com/apache/iceberg-python/blob/c6c5024b72fab9d0f46470b6c45f48281561de4f/pyiceberg/catalog/hive.py#L931-L934)), so nothing is sent for them.

**Cause in Hive.** Even if PyIceberg sent a blank value, Hive would not clear either field. From 3.0 on, its `ObjectStore.alterDatabase` writes them only when they are not blank, for example in 4.2.1:

```java
if (org.apache.commons.lang3.StringUtils.isNotBlank(db.getDescription())) {
  mdb.setDescription(db.getDescription());
}
if (org.apache.commons.lang3.StringUtils.isNotBlank(db.getLocationUri())) {
  mdb.setLocationUri(db.getLocationUri());
}
```

Even earlier in the same request, the handler turns the location into a `Path` whenever it is not `null`, so an empty string fails there. Hive 2 goes further: its `alterDatabase` writes only the parameters and the owner, so once a namespace is created its comment and location can't be changed at all, not even to a new value. Hive SQL can't clear a database comment either: [`ALTER DATABASE`](https://github.com/apache/hive/blob/4491a2546244a5ed0962997de42d3a0d96b04fe9/parser/src/java/org/apache/hadoop/hive/ql/parse/AlterClauseParser.g#L183-L189) has no COMMENT clause, only properties, owner and location.

<details>
<summary>What each Hive release does, with source links</summary>

| Hive | New comment or location | Blank or `None` comment | `None` location | `""` location | Source | Checked |
|---|---|---|---|---|---|---|
| 2.3.10 | ignored | ignored | ignored | ignored | [`alter_database`](https://github.com/apache/hive/blob/5160d3af392248255f68e41e1e0557eae4d95273/metastore/src/java/org/apache/hadoop/hive/metastore/HiveMetaStore.java#L1003-L1017) passes to [`alterDatabase`](https://github.com/apache/hive/blob/5160d3af392248255f68e41e1e0557eae4d95273/metastore/src/java/org/apache/hadoop/hive/metastore/ObjectStore.java#L823-L845), which never writes either field | source |
| 3.0.0 | applied | ignored | ignored | error | [handler](https://github.com/apache/hive/blob/ce61711a5fa54ab34fc74d86d521ecaeea6b072a/standalone-metastore/src/main/java/org/apache/hadoop/hive/metastore/HiveMetaStore.java#L1330-L1331), [`alterDatabase`](https://github.com/apache/hive/blob/ce61711a5fa54ab34fc74d86d521ecaeea6b072a/standalone-metastore/src/main/java/org/apache/hadoop/hive/metastore/ObjectStore.java#L1052-L1080) | source |
| 3.1.3 | applied | ignored | ignored | error | [handler](https://github.com/apache/hive/blob/4df4d75bf1e16fe0af75aad0b4179c34c07fc975/standalone-metastore/src/main/java/org/apache/hadoop/hive/metastore/HiveMetaStore.java#L1390-L1391), [`alterDatabase`](https://github.com/apache/hive/blob/4df4d75bf1e16fe0af75aad0b4179c34c07fc975/standalone-metastore/src/main/java/org/apache/hadoop/hive/metastore/ObjectStore.java#L1056-L1084) | source |
| 4.0.1 | applied | ignored | ignored | error | [handler](https://github.com/apache/hive/blob/3af4517eb8cfd9407ad34ed78a0b48b57dfaa264/standalone-metastore/metastore-server/src/main/java/org/apache/hadoop/hive/metastore/HMSHandler.java#L1510-L1511), [`alterDatabase`](https://github.com/apache/hive/blob/3af4517eb8cfd9407ad34ed78a0b48b57dfaa264/standalone-metastore/metastore-server/src/main/java/org/apache/hadoop/hive/metastore/ObjectStore.java#L1004-L1035) | source |
| 4.2.1 | applied | ignored | ignored | error | [handler](https://github.com/apache/hive/blob/5399e73aade192795d867ae6be9c6423068024f6/standalone-metastore/metastore-server/src/main/java/org/apache/hadoop/hive/metastore/HMSHandler.java#L1508-L1509), [`alterDatabase`](https://github.com/apache/hive/blob/5399e73aade192795d867ae6be9c6423068024f6/standalone-metastore/metastore-server/src/main/java/org/apache/hadoop/hive/metastore/ObjectStore.java#L938-L966) | run live and source |

Only 4.2.1 was run; the other rows come from reading the source at each release tag. 2.3.10 is the last 2.x release.

</details>

<details>
<summary>Java and Go have the same gap</summary>

| Client | Remove `comment` | Remove `location` | Source |
|---|---|---|---|
| Java | returns `true`, comment stays | returns `true`, location stays | [`HiveCatalog.removeProperties`](https://github.com/apache/iceberg/blob/213ae8eb5405bbcb2fce2a989773cc331b57e661/hive-metastore/src/main/java/org/apache/iceberg/hive/HiveCatalog.java#L650-L667) |
| Go | reported as removed, comment stays | sends `""`, so the same Thrift error on Hive 3.x and 4.x | [`UpdateNamespaceProperties`](https://github.com/apache/iceberg-go/blob/7d009a7f2feeb21135bab08c4698694e1ede4c1a/catalog/hive/hive.go#L963-L999), gohive [`LocationUri`](https://github.com/beltran/gohive/blob/3434a0f01512e3c50ab353b196ed6b3d8924156a/hive_metastore/hive_metastore.go#L11033) |

Java always returns `true` ("Always successful, otherwise exception is thrown"), although [`SupportsNamespaces.removeProperties`](https://github.com/apache/iceberg/blob/213ae8eb5405bbcb2fce2a989773cc331b57e661/api/src/main/java/org/apache/iceberg/catalog/SupportsNamespaces.java#L146) says "true if the properties were successfully removed, false otherwise". Both rows come from reading the code; I haven't run the Java or Go clients.

</details>

**Proposal.** Fail clearly instead of quietly doing nothing:
- `update_namespace_properties` raises `ValueError` before writing anything when the removals include `comment` or `location`, or the updates set either to a blank value.
- With `hive.hive2-compatible` set, it raises for any change to either key, including a new non-blank value, because Hive 2 can't change them once the namespace exists.
- An integration test against the real metastore checks Hive's behaviour: a blank or `None` comment and a `None` location are kept, and an `""` location is rejected. If Hive starts clearing these values, that test fails and the check can be removed.

### Willingness to contribute

- [X] I can contribute a fix for this bug independently
- [ ] I would be willing to contribute a fix for this bug with guidance from the Iceberg community
- [ ] I cannot contribute a fix for this bug at this time

