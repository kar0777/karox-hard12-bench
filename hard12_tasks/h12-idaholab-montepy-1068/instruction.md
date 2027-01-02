You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

MontePy Surface Complements Are Wrong

## Bug Description

MontePy allows you to take the complement of a halfspace by using Python's complement operator, `~`.

The complement in MCNP is indicated by the octothorpe `#`. In MCNP geometry definitions (Section 2.2.1 of the user's manual):
<img width="1245" height="322" alt="image" src="https://github.com/user-attachments/assets/63ab84c6-d09c-4c70-be56-bdf6e50d3f11" />

The manual also notes that, "The form `#(n)` is not allowed; it is functionally available as the equivalent of `-n`."

Presently, taking the complement of Surface _n_ results in `#n`. Because the octothorpe without parentheses is the complement is of another **cell**, this is an error! This behavior can also result in invalid region definitions.




## To Reproduce

<!-- A short code snippet of what you have ran. Please change or remove any specific values or anything that can't be public. For example: --> 

``` python
import montepy
c = montepy.Cell(number=1)
s = montepy.SphereAtOrigin(number=1)
z = montepy.ZPlane(number=2)
(~c).mcnp_str()
(~(+s)).mcnp_str()
(~(-s)).mcnp_str() 
(~~(-s)).mcnp_str()
(~(-so & +z)).mcnp_str()
```

## Error Message 

```
"#1"       | valid
"#1"       | MCNP reads this as the complement of CELL 1, not SURFACE 1
"#-1"      | not valid MCNP
"#( #-1)"  | very not valid MCNP
"#(-1 2)"  | weird but valid
```



## Version

Post v0.2.0


